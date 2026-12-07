"""Ordinary firmware transfer extracted from the maintainer's DJI Service Tool.

Source: Moduller/FirmwareFlasher/firmware_flasher.py,
SHA256 47fe7b0a43f20b59ad5c59c44dfcd0ebe0afcb3cd9d26165daa43d5f097067a7.
Preserves package ordering, normal legacy-air2/modern transfer, install telemetry,
and reconnect/version evidence. No access-opening workflow or network discovery.

OSDSS adaptations: explicit aircraft profiles, strict model metadata/declarations,
strict ACK/correlation/checksum handling, finite deadlines, checked writes and
separate transfer/install/version results. Metadata is not cryptographic proof;
certificate_verified and hardware_verified remain False. The caller verifies
physical model identity, authorizes the update, owns all exclusive connections
(including reconnect replacements), and supplies bounded read/write methods.
The engine neither opens nor closes transports. Source progress/log wording is
preserved; callbacks must not raise. There is no cancellation/rollback promise.
"""
from __future__ import annotations

import datetime
import hashlib
import os
import re
import shutil
import struct
import tarfile
import tempfile
import threading
import time
import xml.etree.ElementTree as ET
import zipfile
from types import MappingProxyType

from .camera_service.protocol import build_packet, parse_packet, SOF
from .camera_service.transport import read_packet, validate_timeout
from .firmware_profiles import firmware_profile_for

__all__ = ["FirmwareFlasher", "inspect_firmware_package"]

_TARGET_NAMES = {
    1: "Kamera", 3: "Ucus kontrolcusu", 4: "Gimbal", 5: "Merkez kart",
    6: "Kumanda radyosu", 7: "Wi-Fi", 8: "Video kodlayici",
    9: "Lightbridge MCU", 10: "Batarya firmware", 11: "Batarya kontrolcusu",
    12: "ESC", 13: "Video kod cozucu", 14: "Kumanda Lightbridge MCU",
    15: "USB kontrolcusu", 16: "Alici USB kontrolcusu", 17: "Gorsel konumlama",
    19: "Hava FPGA", 20: "Kumanda FPGA", 25: "IMU", 26: "RTK", 29: "PMU",
}

def _decode_version(value):
    return "%02d.%02d.%04d" % ((value >> 24) & 0xff,
                                (value >> 16) & 0xff, value & 0xffff)

def _inspect_xv4(path):
    """Klasik DJI xV4 kapsayici basligi ve modul tablosunu okur."""
    with open(path, "rb") as stream:
        header = stream.read(64)
        if len(header) != 64:
            return None
        magic, magic_ver, header_end, timestamp = struct.unpack_from("<IHHI", header, 0)
        if magic != 0x12345678:
            return None
        manufacturer = header[12:28].split(b"\x00", 1)[0].decode("ascii", "replace")
        model = header[28:44].split(b"\x00", 1)[0].decode("ascii", "replace")
        entry_count = struct.unpack_from("<H", header, 44)[0]
        latest_enc, rollback_enc = struct.unpack_from("<ii", header, 46)
        if entry_count <= 0 or entry_count > 512 or header_end < 64:
            raise ValueError("Gecersiz xV4 firmware modul tablosu.")
        entries = []
        for index in range(entry_count):
            raw = stream.read(52)
            if len(raw) != 52:
                raise ValueError("xV4 firmware modul tablosu eksik.")
            target, coding, _reserved, version, offset, stored_len, plain_len = \
                struct.unpack_from("<BBHIIII", raw, 0)
            kind, target_index = target & 0x1f, (target >> 5) & 0x07
            entries.append({
                "index": index, "target": "0x%02X" % target,
                "target_byte": target, "kind": kind, "target_index": target_index,
                "name": _TARGET_NAMES.get(kind, "Modul %d" % kind),
                "version": _decode_version(version), "offset": offset,
                "stored_size": stored_len, "plain_size": plain_len,
                "encryption": (coding >> 4) & 0x0f,
                "stored_md5": raw[20:36].hex(), "plain_md5": raw[36:52].hex(),
            })
        key = 0x5127A564 ^ timestamp
        release_date = None
        try:
            dt = datetime.datetime.fromtimestamp(timestamp, datetime.timezone.utc)
            if 2000 <= dt.year <= 2100:
                release_date = dt.strftime("%Y-%m-%d %H:%M UTC")
        except (OverflowError, OSError, ValueError):
            pass
        return {
            "format": "xV4", "manufacturer": manufacturer, "model": model,
            "models": [model] if model else [], "antirollback": [],
            "version": _decode_version((latest_enc & 0xffffffff) ^ key),
            "rollback_version": _decode_version((rollback_enc & 0xffffffff) ^ key),
            "timestamp": timestamp, "release_date": release_date,
            "date_source": "xV4 header" if release_date else None,
            "modules": entries, "xml_found": False,
        }

def _xml_candidates(blob):
    """Bir DJI paketindeki XML yapilandirma bloklarini guvenle ayikla."""
    if not blob:
        return []
    found = []
    # Paketlerde XML bazen duz, bazen ikili basliklar arasinda gomuludur.
    lower = blob.lower()
    consumed = 0
    for match in re.finditer(br"<(dji|firmware|config)\b", lower):
        if match.start() < consumed:
            continue
        closing = b"</" + match[1] + b">"
        end = lower.find(closing, match.end())
        if end >= 0:
            consumed = end + len(closing)
            found.append(blob[match.start():consumed])
    return found

def inspect_firmware_package(path):
    """Firmware dosyasini degistirmeden model/ARB/modul ipuclarini okur.

    Bu fonksiyon flash rotasi secmez. Yalnizca pakette acikca bulunan metadata
    alanlarini dondurur; boylece model uyusmazligi ve tahmini hedef kullanimi
    engellenebilir.
    """
    path = os.path.abspath(path)
    if not os.path.isfile(path):
        raise ValueError("Firmware dosyasi bulunamadi: %s" % path)
    xv4 = _inspect_xv4(path)
    if xv4 is not None:
        xv4.update({"path": path, "size": os.path.getsize(path),
                    "embedded_models": list(xv4["models"]), "filename_models": [],
                    "certificate_present": False, "certificate_verified": False})
        return xv4

    blobs = []
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path, "r") as archive:
            for info in archive.infolist():
                if info.file_size > 8 * 1024 * 1024:
                    continue
                if info.filename.lower().endswith((".xml", ".cfg", ".txt", ".cfg.sig")):
                    blobs.append(archive.read(info))
    elif tarfile.is_tarfile(path):
        with tarfile.open(path, "r:*") as archive:
            for info in archive.getmembers():
                if (info.isfile() and info.size <= 8 * 1024 * 1024
                        and info.name.lower().endswith((".xml", ".cfg", ".txt", ".cfg.sig"))):
                    stream = archive.extractfile(info)
                    if stream is not None:
                        with stream:
                            blobs.append(stream.read())
    else:
        # XML/config metadatasi genellikle paket basindadir. Bellek tuketimini
        # sinirlamak icin ilk ve son 8 MiB yeterlidir.
        size = os.path.getsize(path)
        with open(path, "rb") as stream:
            blobs.append(stream.read(8 * 1024 * 1024))
            if size > 8 * 1024 * 1024:
                stream.seek(max(0, size - 8 * 1024 * 1024))
                blobs.append(stream.read(8 * 1024 * 1024))

    result = {"path": path, "size": os.path.getsize(path), "format": "unknown",
              "models": [], "embedded_models": [], "filename_models": [],
              "version": None, "release_date": None, "date_source": None,
              "antirollback": [], "modules": [], "xml_found": False,
              "certificate_present": False, "certificate_verified": False}
    texts = []
    for blob in blobs:
        low_blob = blob.lower()
        if (b"cfg.sig" in low_blob or b"config.sig" in low_blob or
                b"-----begin certificate-----" in low_blob or
                b"-----begin pkcs7-----" in low_blob):
            result["certificate_present"] = True
        candidates = _xml_candidates(blob)
        if not candidates and b"antirollback" in blob.lower():
            candidates = [blob]
        for raw in candidates:
            text = raw.decode("utf-8", "replace")
            texts.append(text)
            try:
                root = ET.fromstring(text)
            except (ET.ParseError, ValueError):
                continue
            result["xml_found"] = True
            for node in root.iter():
                attrs = {str(k).lower(): str(v) for k, v in node.attrib.items()}
                tag = str(node.tag).split("}")[-1].lower()
                if tag == "device" and attrs.get("id"):
                    result["embedded_models"].append(attrs["id"])
                if tag == "firmware" and attrs.get("formal"):
                    result.setdefault("package_versions", []).append(attrs["formal"])
                if tag == "release" and attrs.get("version") and attrs.get("antirollback", "").isdecimal():
                    result.setdefault("release_levels", []).append((attrs["version"], int(attrs["antirollback"])))
                if not result["version"]:
                    for key in ("version", "firmware_version", "package_version"):
                        value = attrs.get(key, "").strip()
                        if value:
                            result["version"] = value
                            break
                if not result["release_date"]:
                    for key in ("release_date", "publish_date", "published_at",
                                "build_date", "create_date", "created_at", "date"):
                        value = attrs.get(key, "").strip()
                        if value:
                            result["release_date"] = value
                            result["date_source"] = "manifest:%s" % key
                            break
                for key in ("model", "product", "product_name", "device", "id"):
                    value = attrs.get(key, "").strip()
                    if value and re.search(r"[A-Za-z]", value):
                        result["models"].append(value)
                        if key in ("model", "product", "product_name", "device"):
                            result["embedded_models"].append(value)
                for key in ("antirollback", "antirollback_ext", "arb"):
                    value = attrs.get(key, "").strip()
                    if value:
                        result["antirollback"].append(value)
                if tag in ("module", "firmware", "file"):
                    item = {k: v for k, v in attrs.items() if k in
                            ("id", "name", "type", "target", "receiver", "version",
                             "size", "order", "upgrade_order")}
                    payload_name = (node.text or "").strip()
                    if payload_name:
                        item["file"] = payload_name
                    if item:
                        result["modules"].append(item)
    # Bozuk/ikili arasina gomulu XML'de de temel alanlari kacirma.
    joined = "\n".join(texts)
    result["models"] += re.findall(
        r'(?i)(?:model|product|device)\s*=\s*["\']([^"\']+)', joined)
    result["antirollback"] += re.findall(
        r'(?i)(?:antirollback(?:_ext)?|arb)\s*=\s*["\']([^"\']+)', joined)
    result["models"] = list(dict.fromkeys(result["models"]))
    result["antirollback"] = list(dict.fromkeys(result["antirollback"]))
    filename = os.path.basename(path)
    if filename.lower().endswith(".sig"):
        result["certificate_present"] = True
    known_models = re.findall(r"(?i)(?<![A-Za-z0-9])(?:wa|wm)\d{3,4}[a-z0-9]*(?![A-Za-z0-9])",
                              filename)
    result["models"] = list(dict.fromkeys(result["models"] + known_models))
    result["filename_models"] = list(known_models)
    if not result["version"]:
        version_match = re.search(
            r"(?i)(?:^|[_-])v?(\d{1,2}[._]\d{1,2}[._]\d{3,4})(?:[_-]|\.)",
            filename)
        if version_match:
            result["version"] = version_match.group(1).replace("_", ".")
    if not result["release_date"]:
        date_match = re.search(r"(?<!\d)(20\d{2})(\d{2})(\d{2})(?!\d)", filename)
        if date_match:
            result["release_date"] = "%s-%s-%s" % date_match.groups()
            result["date_source"] = "filename"
    arb_match = re.search(r"(?i)arb[_-]?(\d+)", filename)
    if arb_match:
        result["antirollback"] = list(dict.fromkeys(
            result["antirollback"] + [arb_match.group(1)]))
    if result["format"] == "unknown" and filename.lower().endswith((".bin", ".sig", ".fw")):
        result["format"] = "raw-module"
    if not result["modules"] and filename.lower().endswith((".bin", ".sig", ".fw")):
        result["modules"] = [{"name": filename, "type": "raw"}]

    # Yeni DJI system paketleri TAR/ZIP kapsayicisi olabilir. Manifestteki modul
    # adlarini gercek arsiv uyeleriyle eslestir; aktarim ekranina yalniz gercekte
    # gonderilecek modulleri ve aktarim sirasindaki byte araliklarini ver.
    try:
        members = {}
        if tarfile.is_tarfile(path):
            with tarfile.open(path, "r:*") as archive:
                members = {
                    os.path.basename(member.name).lower(): int(member.size)
                    for member in archive.getmembers() if member.isfile()
                }
        elif zipfile.is_zipfile(path):
            with zipfile.ZipFile(path, "r") as archive:
                members = {
                    os.path.basename(member.filename).lower(): int(member.file_size)
                    for member in archive.infolist() if not member.is_dir()
                }
        if members:
            member_codes = []
            for member_name in members:
                member_codes.extend(re.findall(
                    r"(?i)(?<![A-Za-z0-9])(?:wa|wm)\d{3,4}[a-z0-9]*(?![A-Za-z0-9])",
                    member_name))
            result["models"] = list(dict.fromkeys(
                result["models"] + member_codes))
            result["filename_models"].extend(member_codes)
            if any(name.endswith(".sig") for name in members):
                result["certificate_present"] = True
                result["format"] = "signed-package"
            physical_modules = []
            for module in result["modules"]:
                payload_name = os.path.basename(str(module.get("file") or "")).lower()
                member = members.get(payload_name)
                if member is not None:
                    module["stored_size"] = int(member)
                    physical_modules.append(module)
            # cfg.sig tam paket manifestini anlatabilir; secilen servis paketi
            # bunun yalniz belirli modullerini tasiyorsa arayuzde mevcut olmayan
            # modulleri "bekliyor/yuklendi" diye gostermemeliyiz.
            if physical_modules:
                # DJI paketindeki ``order`` / ``upgrade_order`` alani cihazda
                # uygulanacak siradir. Alfabetik siralama WM246 gibi paketlerde
                # gercek Assistant akisini bozar (ornegin 1200,1203,1202,1201).
                # Sirasi yazilmayan kayitlar manifestteki yerini korur.
                indexed_modules = list(enumerate(physical_modules))

                def manifest_order(pair):
                    index, module = pair
                    raw_order = module.get("upgrade_order", module.get("order"))
                    try:
                        return (0, int(str(raw_order), 0), index)
                    except (TypeError, ValueError):
                        return (1, index, index)

                physical_modules = [module for _index, module in
                                    sorted(indexed_modules, key=manifest_order)]
                transfer_offset = 0
                for module in physical_modules:
                    module["offset"] = transfer_offset
                    transfer_offset += int(module.get("stored_size") or 0)
                result["modules"] = physical_modules
    except (tarfile.TarError, zipfile.BadZipFile, OSError, ValueError):
        pass
    return result

class FirmwareFlasher:

    def _next_seq(self):
        self._seq = self._seq + 1 & 65535
        return self._seq

    def _acknowledge_upgrade_final(self):
        """Modern upgrade-center final push'ini referans arac gibi teslim al.

        WM162 Drone-Hacks canli kaydinda 00/42=04 01 00 paketinin hemen
        ardindan PC -> upgrade-center 00/41, payload=04, flags=0x00 gider.
        Bu bir cevap bekleyen komut degil, final durum bildirimine ACK'tir.
        """
        if not self.profile.get('upgrade_final_ack'):
            return False
        packet = build_packet(sender=self.profile['sender'], receiver=self.profile['receiver'], cmd_set=0, cmd_id=65, payload=b'\x04', flags=0, seq=self._next_seq(), sender_index=int(self.profile.get('sender_index', 0)), receiver_index=int(self.profile.get('receiver_index', 0)))
        try:
            self._write(packet)
        except Exception as exc:
            self.log('Firmware kurulum finali 00/41 ile onaylanamadı: %s' % exc)
            if self.profile.get('upgrade_final_ack_required'):
                raise RuntimeError('Firmware kurulum finali cihaza teslim edilemedi (00/41).') from exc
            return False
        self._upgrade_final_ack_sent = True
        self.log('Firmware kurulum finali referans akışla onaylandı (00/42=04 -> 00/41=04).')
        return True

    def _report_upgrade_status(self):
        if not self.profile.get('report_status'):
            return
        reply = self._command(12, b'\x00')
        if not self._ack_ok(reply):
            raise RuntimeError('Firmware kurulum telemetrisi açılamadı.')

    @staticmethod
    def _decode_upgrade_state(payload):
        """Referans flasher'daki 00/42 cihaz-ici kurulum durumunu cozumle."""
        data = bytes(payload or b'')
        if not data:
            return {'state': 'unknown', 'percent': None, 'raw': data}
        phase = data[0]
        if phase == 1:
            return {'state': 'verifying', 'percent': None, 'raw': data}
        if phase == 2:
            return {'state': 'confirming', 'percent': None, 'raw': data}
        if phase == 3:
            percent = max(0, min(100, int(data[1]) if len(data) > 1 else 0))
            return {'state': 'installing', 'percent': percent, 'raw': data}
        if phase == 4:
            result = data[1] if len(data) > 1 else None
            if result in (None, 0, 1):
                return {'state': 'complete', 'percent': 100, 'raw': data}
            if result == 2:
                return {'state': 'failed', 'percent': None, 'raw': data}
            if result == 8:
                return {'state': 'mismatch', 'percent': None, 'raw': data}
            return {'state': 'unknown', 'percent': None, 'raw': data}
        result = data[1] if len(data) > 1 and phase == 0 else None
        if result == 1:
            return {'state': 'complete', 'percent': 100, 'raw': data}
        if result == 2:
            return {'state': 'failed', 'percent': None, 'raw': data}
        if result == 8:
            return {'state': 'mismatch', 'percent': None, 'raw': data}
        return {'state': 'unknown', 'percent': None, 'raw': data}

    def _wait_upgrade_completion(self):
        """00/42 telemetrisiyle cihazdaki gercek kurulum sonunu bekle."""
        timeout = self.profile['install_timeout']
        deadline = time.monotonic() + timeout
        last_state = None
        last_status_at = time.monotonic()
        install_progress = 80
        last_silence_reconnect_at = 0.0
        read_error_since = None
        reconnecting = False
        silence_limit = max(10.0, float(self.profile.get('install_silence_reconnect', 20.0)))

        def reconnect_if_upgrade_status_stale():
            """Reopen LibUSB when 00/42 is missing, even amid other telemetry."""
            nonlocal last_silence_reconnect_at, last_status_at
            nonlocal read_error_since, reconnecting
            now = time.monotonic()
            is_libusb = hasattr(self.transport, '_ep_out') and hasattr(self.transport, '_ep_in')
            if not (is_libusb and self.reconnect is not None and (now - last_status_at >= silence_limit) and (now - last_silence_reconnect_at >= silence_limit)):
                return False
            last_silence_reconnect_at = now
            reconnecting = True
            remaining = max(1.0, deadline - now)
            self.log('Firmware 00/42 kurulum durumu %.0f saniyedir gelmiyor; LibUSB hattı yeniden açılıyor.' % (now - last_status_at))
            self.progress(install_progress, 'Kurulum bağlantısı yenileniyor')
            new_transport = self.reconnect(min(float(self.profile.get('reconnect_timeout', 240.0)), remaining))
            if new_transport is None:
                raise RuntimeError('Firmware kurulumu sırasında LibUSB bağlantısı yeniden açılamadı.')
            self.transport = new_transport
            self.log('Firmware LibUSB bağlantısı yenilendi; 00/42 sonucu bekleniyor.')
            self.progress(install_progress, 'Kurulum sonucu doğrulanıyor')
            last_status_at = time.monotonic()
            read_error_since = None
            reconnecting = False
            return True
        while time.monotonic() < deadline:
            parsed = None
            if self._pending_frames:
                parsed = self._pending_frames.pop(0)
            else:
                try:
                    raw = self._read_frame(timeout=min(1.0, max(0.001, deadline - time.monotonic())))
                    if raw:
                        parsed = parse_packet(raw)
                    else:
                        read_exc = getattr(self.transport, '_last_read_error', None)
                        if read_exc is not None:
                            error_name = type(read_exc).__name__.casefold()
                            error_text = str(read_exc).casefold()
                            is_timeout = 'timeout' in error_name or 'timed out' in error_text or 'operation timed out' in error_text
                            if not is_timeout:
                                raise ConnectionError('Firmware USB hattı cihazdan ayrıldı: %s' % read_exc) from read_exc
                        if reconnect_if_upgrade_status_stale():
                            continue
                    read_error_since = None
                except Exception as exc:
                    if read_error_since is None:
                        read_error_since = time.monotonic()
                        self.log('Cihaz-içi kurulum telemetrisi bekleniyor: %s' % exc)
                    if self.reconnect is not None and (not reconnecting):
                        reconnecting = True
                        remaining = max(1.0, deadline - time.monotonic())
                        self.log('Firmware kurulumu sırasında bağlantı değişti; cihazın yeniden gelmesi bekleniyor.')
                        self.progress(install_progress, 'Cihaz yeniden bağlanıyor')
                        try:
                            new_transport = self.reconnect(min(240.0, remaining))
                        except Exception as reconnect_exc:
                            new_transport = None
                            self.log('Firmware yeniden bağlantı hatası: %s' % reconnect_exc)
                        if new_transport is not None:
                            self.transport = new_transport
                            self.log('Firmware kurulum bağlantısı yeniden kuruldu; 00/42 sonucu bekleniyor.')
                            self.progress(install_progress, 'Kurulum sonucu doğrulanıyor')
                            read_error_since = None
                            reconnecting = False
                            continue
                        raise RuntimeError('Cihaz firmware kurulumu sırasında yeniden bağlanamadı; sonuç doğrulanamadı.') from exc
                    elif time.monotonic() - read_error_since >= 10.0:
                        raise RuntimeError('Bağlantı kesildi; cihaz-içi firmware kurulum sonucu doğrulanamadı.') from exc
                    time.sleep(0.2)
                    continue
            if not isinstance(parsed, dict) or parsed.get('cmd_set') != 0 or parsed.get('cmd_id') != 66 or (not self._from_target(parsed)):
                if reconnect_if_upgrade_status_stale():
                    continue
                continue
            last_status_at = time.monotonic()
            status = self._decode_upgrade_state(parsed.get('payload', b''))
            marker = (status['state'], status.get('percent'))
            if marker == last_state:
                continue
            last_state = marker
            state = status['state']
            if state == 'verifying':
                self.log('Firmware cihaz tarafından doğrulanıyor (00/42).')
                self.progress(install_progress, 'Firmware doğrulanıyor')
            elif state == 'confirming':
                self.log('Firmware cihaz tarafından onaylanıyor (00/42).')
                self.progress(install_progress, 'Firmware onaylanıyor')
            elif state == 'installing':
                percent = int(status.get('percent') or 0)
                self.log('Cihaz firmware kurulumu: %%%d' % percent)
                install_progress = max(install_progress, 80 + 19 * min(100, percent) // 100)
                self.progress(install_progress, 'Cihaz firmware kurulumu: %%%d' % percent)
            elif state == 'complete':
                self.log('Firmware kurulumu cihaz tarafından tamamlandı (00/42).')
                final_ack_sent = self._acknowledge_upgrade_final()
                if final_ack_sent and self.profile.get('reboot_after_install', True) and self.profile.get('restart_on_final_ack', True):
                    time.sleep(max(0.0, float(self.profile.get('final_ack_restart_delay', 0.25))))
                    try:
                        self._send_restart_command()
                        self._restart_sent_after_final_ack = True
                    except Exception as exc:
                        self.log('Final sonrası yeniden başlatma cihaz ayrılmadan gönderilemedi: %s' % exc)
                if self._post_verify_required or self.profile.get('verify_module_id'):
                    self.progress(99, 'Kurulum tamamlandı; sürüm doğrulanacak')
                else:
                    self.progress(100, 'Firmware kurulumu tamamlandı')
                self._result['installation_completed'] = True
                return status
            elif state == 'failed':
                self.log('Tanı: Firmware kurulum ret yanıtı (00/42): ' + status['raw'].hex())
                raise RuntimeError('Cihaz firmware kurulumunu reddetti.')
            elif state == 'mismatch':
                self.log('Tanı: Firmware kurulum ret yanıtı (00/42): ' + status['raw'].hex())
                raise RuntimeError('Firmware paketi cihazla uyuşmuyor.')
        raise TimeoutError('Cihaz-içi firmware kurulum sonucu alınamadı.')

    @staticmethod
    def _expected_module_version(files, module_id):
        """Aktarim dosya adindan hedef DJI modul surumunu bul."""
        wanted = str(module_id or '').strip().upper().replace('0X', '').zfill(4)
        pattern = re.compile('(?i)(?:^|[_-])%s[_-]v([0-9]+(?:\\.[0-9]+){3})(?=[_.-])' % re.escape(wanted))
        found = []
        for item in files or ():
            name = item[1] if isinstance(item, (tuple, list)) and len(item) > 1 else item
            match = pattern.search(os.path.basename(str(name or '')))
            if match:
                found.append(match.group(1))
        unique = tuple(dict.fromkeys(found))
        if len(unique) > 1:
            raise ValueError('%s modülü için birden fazla hedef sürüm bulundu: %s' % (wanted, ', '.join(unique)))
        return unique[0] if unique else None

    @staticmethod
    def _module_id_for_receiver(receiver_wire):
        """DUML wire adresini DJI'nin ondalik dort haneli modul kimligine cevir.

        Ornekler: 0x48 = type 8/index 2 = 0802; 0x4F = 1502;
        0x28 = 0801. Dosya adlarindaki kimlikler hexadecimal degildir.
        """
        wire = int(receiver_wire) & 255
        return '%02d%02d' % (wire & 31, wire >> 5 & 7)

    @staticmethod
    def _normalise_four_part_version(value):
        parts = str(value or '').strip().lstrip('vV').split('.')
        if len(parts) != 4 or not all((part.isdigit() for part in parts)):
            return None
        return '.'.join(('%02d' % int(part) for part in parts))

    def _expected_version_from_package(self, paths, transfer_names, module_id):
        """Paket/manifestten upgrade-center hedef surumunu modelden bagimsiz bul."""
        wanted = str(module_id or '').strip().upper().replace('0X', '').zfill(4)
        versions = []
        direct = self._expected_module_version(transfer_names, wanted)
        if direct:
            versions.append(direct)
        for path in paths or ():
            package = inspect_firmware_package(path)
            for module in package.get('modules', ()):
                candidate_id = str(module.get('id') or '').strip().upper()
                if not candidate_id and module.get('target_byte') is not None:
                    candidate_id = self._module_id_for_receiver(int(module['target_byte']))
                file_name = str(module.get('file') or module.get('name') or '')
                if os.path.basename(file_name).lower() not in {os.path.basename(n).lower() for n in transfer_names}:
                    continue
                name_id = self._module_id_from_name(file_name)
                if candidate_id != wanted and name_id != wanted:
                    continue
                from_name = self._expected_module_version([file_name], wanted)
                if from_name:
                    versions.append(from_name)
                    continue
                manifest_version = self._normalise_four_part_version(module.get('version'))
                if manifest_version:
                    versions.append(manifest_version)
        normalised = [self._normalise_four_part_version(value) for value in versions]
        unique = tuple(dict.fromkeys((value for value in normalised if value)))
        if len(unique) > 1:
            raise ValueError('%s modülü için birden fazla hedef sürüm bulundu: %s' % (wanted, ', '.join(unique)))
        return unique[0] if unique else None

    def _read_profile_module_version(self, timeout=6.0):
        """Etkin upgrade-center Get_Ver cevabindan dort parcali surumu oku."""
        seq = self._next_seq()
        packet = build_packet(sender=self.profile['sender'], receiver=self.profile['receiver'], cmd_set=0, cmd_id=1, payload=b'', flags=64, seq=seq, sender_index=int(self.profile.get('sender_index', 0)), receiver_index=int(self.profile.get('receiver_index', 0)))
        try:
            if hasattr(self.transport, 'reset_input_buffer'):
                self.transport.reset_input_buffer()
        except Exception:
            pass
        self._write(packet)
        deadline = time.monotonic() + validate_timeout(timeout)
        expected_sender = int(self.profile.get('receiver_wire', 0)) & 255
        expected_receiver = (int(self.profile.get('sender', 0)) | int(self.profile.get('sender_index', 0)) << 5) & 255
        while time.monotonic() < deadline:
            raw = self._read_frame(min(1.0, max(0.001, deadline - time.monotonic())))
            if not raw:
                continue
            try:
                info = parse_packet(raw)
            except Exception:
                continue
            sender_wire = (int(info.get('sender', 0)) | int(info.get('sender_index', 0)) << 5) & 255
            receiver_wire = (int(info.get('receiver', 0)) | int(info.get('receiver_index', 0)) << 5) & 255
            if sender_wire != expected_sender or receiver_wire != expected_receiver or info.get('seq') != seq or (not info.get('flags', 0) & 128) or (info.get('cmd_set') != 0) or (info.get('cmd_id') != 1):
                continue
            payload = bytes(info.get('payload', b'') or b'')
            if len(payload) < 26:
                return None
            return '.'.join(('%02d' % int(value) for value in payload[22:26][::-1]))
        return None

    def _send_restart_command(self):
        """Cihazi kapatmadan yeniden baslat (00/0B operation=01)."""
        reboot_packet = build_packet(sender=10, sender_index=1, receiver=11, cmd_set=0, cmd_id=11, payload=b'\x00\x01' + b'\x00' * 12, flags=64, seq=self._next_seq())
        self._write(reboot_packet)
        self.log('Firmware sonrası kontrollü yeniden başlatma gönderildi (00/0B, operation=01; shutdown kullanılmadı).')

    def _is_transfer_payload(self, name):
        low = os.path.basename(str(name)).lower()
        if low in ('cfg.sig', 'config.sig') or low.endswith('.cfg.sig'):
            return bool(self.profile.get('include_cfg_sig'))
        return low.endswith(('.fw.sig', '.sig'))

    @staticmethod
    def _module_id_from_name(name):
        """Return the four digit DJI module id embedded in a payload name."""
        match = re.search('(?i)(?:^|[_-])([0-9a-f]{4})(?=(?:[_-]|\\.))', os.path.basename(str(name or '')))
        return match.group(1).upper() if match else ''

    def _archive_plan(self, path, module_ids=None):
        """Imzali paket icinden gercekte aktarilacak modul listesini cikar."""
        if tarfile.is_tarfile(path):
            with tarfile.open(path, 'r:*') as archive:
                all_items = [(m.name, int(m.size), 'tar') for m in archive.getmembers() if m.isfile() and int(m.size) > 0]
        elif zipfile.is_zipfile(path):
            with zipfile.ZipFile(path, 'r') as archive:
                all_items = [(m.filename, int(m.file_size), 'zip') for m in archive.infolist() if not m.is_dir() and int(m.file_size) > 0]
        else:
            return []
        basenames = [os.path.basename(item[0]).lower() for item in all_items]
        if len(basenames) != len(set(basenames)):
            raise ValueError('Archive contains ambiguous duplicate basenames')
        signed = [item for item in all_items if self._is_transfer_payload(item[0])]
        selected_ids = {str(value).strip().upper().replace('0X', '').zfill(4) for value in module_ids or () if str(value).strip()}
        if selected_ids:
            signed = [item for item in signed if self._module_id_from_name(item[0]) in selected_ids]
            found_ids = {self._module_id_from_name(item[0]) for item in signed}
            missing = selected_ids - found_ids
            if missing:
                raise ValueError('Firmware paketinde seçilen modül bulunamadı: %s' % ', '.join(sorted(missing)))
        if signed:
            transfer_order = self.profile.get('transfer_module_order')
            if transfer_order:
                cfg = [item for item in signed if self._is_package_config_name(item[0])]
                modules = {self._module_id_from_name(item[0]): item for item in signed if item not in cfg}
                if len(cfg) != 1 or len(modules) != len(signed) - 1 or set(modules) != set(transfer_order):
                    raise ValueError('Firmware modülleri doğrulanmış aktarım sırasıyla eşleşmiyor.')
                return cfg + [modules[code] for code in transfer_order]
            if self.profile.get('manifest_transfer_order'):
                package = inspect_firmware_package(path)
                manifest_modules = list(package.get('modules') or ())
                by_basename = {os.path.basename(item[0]).lower(): item for item in signed}
                cfg_items = [item for item in signed if self._is_package_config_name(item[0])]
                ordered = list(cfg_items)
                used = {os.path.basename(item[0]).lower() for item in cfg_items}
                for module in manifest_modules:
                    name = os.path.basename(str(module.get('file') or '')).lower()
                    if not name or name in used:
                        continue
                    if selected_ids and self._module_id_from_name(name) not in selected_ids:
                        continue
                    item = by_basename.get(name)
                    if item is None:
                        raise ValueError('Firmware manifestindeki modül pakette yok: %s' % name)
                    ordered.append(item)
                    used.add(name)
                missing = [item for item in signed if os.path.basename(item[0]).lower() not in used]
                if missing:
                    raise ValueError('Firmware manifesti aktarım sırasını tüm imzalı modüller için tanımlamıyor: %s' % ', '.join((os.path.basename(item[0]) for item in missing)))
                if not manifest_modules:
                    raise ValueError('Firmware paketinin manifest modül sırası okunamadı.')
                return ordered
            if self.profile.get('preserve_archive_order'):
                return signed
            return sorted(signed, key=lambda item: os.path.basename(item[0]).lower())
        raise ValueError('Archive contains no supported signed firmware modules')

    def _materialize_plan(self, plan, temp_root):
        files = []
        tar_handles = {}
        zip_handles = {}
        try:
            for index, item in enumerate(plan):
                if item.get('path'):
                    target = os.path.join(temp_root, '%03d_module' % index)
                    shutil.copyfile(item['path'], target)
                    if _sha256(target) != item['sha256']:
                        raise ValueError('Firmware changed before transfer')
                    files.append((target, item['name'], int(item['size'])))
                    continue
                archive_path = item['archive']
                safe_name = '%03d_%s' % (index, os.path.basename(item['name']))
                target = os.path.join(temp_root, safe_name)
                if item['archive_type'] == 'tar':
                    archive = tar_handles.get(archive_path)
                    if archive is None:
                        archive = tarfile.open(archive_path, 'r:*')
                        tar_handles[archive_path] = archive
                    source = archive.extractfile(item['member'])
                else:
                    archive = zip_handles.get(archive_path)
                    if archive is None:
                        archive = zipfile.ZipFile(archive_path, 'r')
                        zip_handles[archive_path] = archive
                    source = archive.open(item['member'], 'r')
                if source is None:
                    raise ValueError('Firmware modülü paketten okunamadı: %s' % item['name'])
                with source, open(target, 'wb') as output:
                    while True:
                        chunk = source.read(1024 * 1024)
                        if not chunk:
                            break
                        output.write(chunk)
                if os.path.getsize(target) != int(item['size']):
                    raise ValueError('Firmware modülü eksik çıkarıldı: %s' % item['name'])
                files.append((target, item['name'], int(item['size'])))
        finally:
            for archive in list(tar_handles.values()) + list(zip_handles.values()):
                archive.close()
        return files

    @staticmethod
    def _is_package_config_name(name):
        low = os.path.basename(str(name or '')).lower()
        return low in ('cfg.sig', 'config.sig') or low.endswith('.cfg.sig')

    def _raw_chunk_packet(self, seq, payload):
        return build_packet(sender=self.profile['sender'], receiver=self.profile['receiver'], cmd_set=0, cmd_id=42, payload=payload, flags=0, seq=seq, sender_index=int(self.profile.get('sender_index', 0)), receiver_index=int(self.profile.get('receiver_index', 0)))

    def _flash_legacy(self, files, total_size):
        protocol = str(self.profile.get('protocol', 'legacy-mini'))
        self.progress(0, 'Yükseltme modu açılıyor')
        enter = self._command(7, b'\x00' * 9)
        if not self._ack_ok(enter):
            raise RuntimeError('Cihaz yükseltme modunu reddetti.')
        if self.profile.get('enter_twice'):
            second_enter = self._command(7, b'\x00' * 9)
            if not self._ack_ok(second_enter):
                raise RuntimeError('Cihaz ikinci yükseltme modu komutunu reddetti.')
        path_value = int(self.profile.get('upgrade_path', 1)) & 255
        type_value = int(self.profile.get('upgrade_type', 2)) & 255
        init_payload = b'\x00' + struct.pack('<I', total_size) + b'\x00' * 6 + bytes((path_value, type_value))
        init_reply = self._command(8, init_payload)
        payload = init_reply.get('payload', b'')
        if not self._ack_ok(init_reply):
            raise RuntimeError('Firmware aktarım oturumu açılamadı.')
        block_size = min(980, int(self.profile.get('max_block', 980)))
        if len(payload) >= 3:
            advertised = struct.unpack_from('<H', payload, 1)[0]
            if 64 <= advertised <= block_size:
                block_size = advertised
        self._report_upgrade_status()
        sent = 0
        last_percent = -1
        for path, transfer_name, size in files:
            self.log('Firmware modülü aktarılıyor: %s (%d bayt)' % (transfer_name, int(size)))
            name = transfer_name.encode('utf-8')
            if 'file_open_suffix' in self.profile:
                open_flags = bytes(self.profile.get('file_open_suffix') or ())
            else:
                open_flags = b'\x00\x00' if protocol == 'legacy-air2' else b'\x00\x00\x00'
            open_payload = b'\x01' + struct.pack('<I', size) + bytes((len(name) + 1,)) + name + b'\x00' + open_flags
            open_reply = self._command(42, open_payload)
            if not self._ack_ok(open_reply):
                raise RuntimeError('Firmware dosyası açılamadı: %s' % transfer_name)
            advertised = open_reply.get('payload', b'')
            if len(advertised) >= 3:
                candidate = struct.unpack_from('<H', advertised, 1)[0]
                if 64 <= candidate <= 980:
                    block_size = candidate
            digest = hashlib.md5()
            index = 0
            with open(path, 'rb') as stream:
                while True:
                    chunk = stream.read(block_size)
                    if not chunk:
                        break
                    digest.update(chunk)
                    reply = self._command(42, b'\x02' + struct.pack('<I', index) + chunk, timeout=3.0, retries=2)
                    if reply is not None and (not self._ack_ok(reply)):
                        raise RuntimeError('Firmware bloğu reddedildi: %s · %d' % (transfer_name, index))
                    sent += len(chunk)
                    index += 1
                    pct = sent * 80 // max(1, total_size)
                    if pct != last_percent:
                        self.progress(pct, '%s · blok %d' % (transfer_name, index))
                        last_percent = pct
            try:
                checksum_reply = self._command(42, b'\x03' + digest.digest())
            except TimeoutError:
                if self._is_package_config_name(transfer_name) and (not self.profile.get('strict_cfg_checksum')):
                    raise RuntimeError('Package configuration checksum was not accepted')
                raise
            if not self._ack_ok(checksum_reply):
                checksum_payload = checksum_reply.get('payload', b'')
                self.log('Firmware doğrulama yanıtı: %s · %s' % (transfer_name, bytes(checksum_payload).hex() or '<boş>'))
                if self._is_package_config_name(transfer_name) and (not self.profile.get('strict_cfg_checksum')):
                    raise RuntimeError('Package configuration checksum was not accepted')
                raise RuntimeError('Firmware doğrulaması başarısız: %s (yanıt=%s)' % (transfer_name, bytes(checksum_payload).hex() or 'boş'))
            self.log('Firmware modülü doğrulandı: %s' % transfer_name)
        self._result['transfer_completed'] = True
        self.progress(80, 'Firmware cihazda kuruluyor')
        self._pending_frames.clear()  # Only final-trigger/session telemetry may finish installation.
        final_reply = self._command(10, b'\x00' * 17, timeout=8.0)
        final_payload = final_reply.get('payload', b'')
        self.log('Firmware kurulum tetik cevabı (00/0A): %s' % (bytes(final_payload).hex() or '<boş>'))
        # WM163 can acknowledge the trigger with F7 before reporting installation
        # on the status channel. Only its terminal status can confirm success.
        pending = self.profile.get('pending_install_reply')
        if not self._ack_ok(final_reply) and not (pending is not None and final_payload == pending):
            raise RuntimeError('Firmware kurulumu başlatılamadı.')
        if self.profile.get('install_status'):
            self.progress(80, 'Cihaz firmware kurulumu bekleniyor')
            self._wait_upgrade_completion()
        else:
            self.progress(100, 'Firmware kurulumu başlatıldı; cihaz yeniden başlatılıyor')

    def _flash_modern(self, files, total_size):
        self.progress(0, 'Yükseltme modu açılıyor')
        if not self._ack_ok(self._command(131, b'\x04', retries=int(self.profile.get('enter_retries', 3)))):
            raise RuntimeError('Cihaz yükseltme modunu reddetti.')
        init = b'\x00' + struct.pack('<I', total_size) + bytes.fromhex('00000000020001')
        init_reply = self._command(132, init)
        if not self._ack_ok(init_reply):
            raise RuntimeError('Firmware aktarım oturumu açılamadı.')
        block_size = min(980, int(self.profile.get('max_block', 980)))
        payload = init_reply.get('payload', b'')
        for pos in range(0, max(0, len(payload) - 1)):
            candidate = struct.unpack_from('<H', payload, pos)[0]
            if 64 <= candidate <= block_size:
                block_size = candidate
                break
        sent = 0
        transfer_started = time.monotonic()
        for path, transfer_name, size in files:
            file_started = time.monotonic()
            name = transfer_name.encode('utf-8')
            open_payload = b'\x01' + struct.pack('<I', size) + bytes((len(name) + 1,)) + name + b'\x00\x00\x01\x01'
            if not self._ack_ok(self._command(42, open_payload)):
                raise RuntimeError('Firmware dosyası açılamadı: %s' % transfer_name)
            digest = hashlib.md5()
            index = 0
            batch = bytearray()
            batch_count = max(1, int(self.profile.get('raw_chunk_batch', 1)))
            if hasattr(self.transport, '_ep_out') and hasattr(self.transport, '_ep_in'):
                batch_count = max(batch_count, int(self.profile.get('libusb_raw_chunk_batch', 5)))
            self.log('USB hızlı aktarımı: blok=%d bayt, toplu gönderim=%d paket (~%d KiB).' % (block_size, batch_count, batch_count * (block_size + 18) // 1024))
            last_reported_pct = -1
            paced_bytes = 0
            pace_started = time.monotonic()
            with open(path, 'rb') as stream:
                while True:
                    chunk = stream.read(block_size)
                    if not chunk:
                        break
                    digest.update(chunk)
                    data_payload = b'\x04' + struct.pack('<I', index) + chunk
                    batch += self._raw_chunk_packet(self._next_seq(), data_payload)
                    if len(batch) >= batch_count * (block_size + 18) or len(chunk) < block_size:
                        self._write(bytes(batch))
                        paced_bytes += len(batch)
                        batch.clear()
                        rate = float(self.profile.get('transfer_bytes_per_second', 0))
                        if rate:
                            time.sleep(max(0, paced_bytes / rate - (time.monotonic() - pace_started)))
                    sent += len(chunk)
                    index += 1
                    pct = sent * 80 // max(1, total_size)
                    if pct != last_reported_pct:
                        last_reported_pct = pct
                        elapsed = max(0.001, time.monotonic() - transfer_started)
                        speed_mib = sent / 1048576.0 / elapsed
                        self.progress(pct, '%s · %.2f MB/s' % (transfer_name, speed_mib))
            if batch:
                self._write(bytes(batch))
            try:
                checksum_reply = self._command(42, b'\x03' + digest.digest())
            except TimeoutError:
                if self._is_package_config_name(transfer_name) and (not self.profile.get('strict_cfg_checksum')):
                    raise RuntimeError('Package configuration checksum was not accepted')
                raise
            if not self._ack_ok(checksum_reply):
                checksum_payload = checksum_reply.get('payload', b'')
                self.log('Firmware doğrulama yanıtı: %s · %s' % (transfer_name, bytes(checksum_payload).hex() or '<boş>'))
                if self._is_package_config_name(transfer_name) and (not self.profile.get('strict_cfg_checksum')):
                    raise RuntimeError('Package configuration checksum was not accepted')
                raise RuntimeError('Firmware doğrulaması başarısız: %s (yanıt=%s)' % (transfer_name, bytes(checksum_payload).hex() or 'boş'))
            self.log('Firmware modülü doğrulandı: %s' % transfer_name)
            file_elapsed = max(0.001, time.monotonic() - file_started)
            self.log('Firmware modül aktarım hızı: %s · %.2f MB/s' % (transfer_name, size / 1048576.0 / file_elapsed))
        self._result['transfer_completed'] = True
        self.progress(80, 'Aktarım tamamlanıyor')
        time.sleep(max(0.0, float(self.profile.get('finalize_delay', 0.0))))
        self._pending_frames.clear()  # Discard installation states received before finalization.
        final_reply = self._command(133, b'\x00' * 16, timeout=8.0)
        final_payload = final_reply.get('payload', b'')
        final_codes = tuple((int(value) & 255 for value in self.profile.get('final_success_codes', (0, 6, 245))))
        self.log('Firmware kurulum tetik cevabı (00/85): %s' % (bytes(final_payload).hex() or '<boş>'))
        if not final_payload or final_payload[0] not in final_codes:
            raise RuntimeError('Firmware oturumu kapatılamadı.')
        if self.profile.get('install_status'):
            self.progress(80, 'Cihaz firmware kurulumu bekleniyor')
            self._wait_upgrade_completion()
        else:
            self.progress(100, 'Firmware başarıyla aktarıldı')


    def __init__(self, transport, expected_model, *, log=None, progress=None,
                 reconnect=None, install_timeout=1200.0,
                 reconnect_timeout=240.0, version_timeout=120.0):
        """Use a caller-owned exclusive normal service connection.

        reconnect(timeout_seconds) must reopen the same caller-selected aircraft,
        verify its identity, and return a bounded transport. It must respect the
        supplied deadline. The caller owns cleanup of every returned connection.
        No FTP endpoint, device discovery, driver setup or access helper exists
        in this transport. Each aircraft uses its own model configuration.
        """
        profile = dict(firmware_profile_for(expected_model))
        for key, value in (("install_timeout", install_timeout),
                           ("reconnect_timeout", reconnect_timeout),
                           ("version_verify_timeout", version_timeout)):
            profile[key] = validate_timeout(value)
        for callback in (log, progress, reconnect):
            if callback is not None and not callable(callback):
                raise TypeError("Firmware callbacks must be callable")
        self.profile = MappingProxyType(profile)
        self.transport = transport
        self.log = log or (lambda _message: None)
        self.progress = progress or (lambda _percent, _message: None)
        self.reconnect = reconnect
        self._seq = (profile.get("initial_seq", 1) - 1) & 0xffff
        self._pending_frames = []
        self._post_verify_required = False
        self._upgrade_final_ack_sent = False
        self._restart_sent_after_final_ack = False
        self._post_verify_module = None
        self._post_verify_expected = None
        self._bindings = []
        self._result = self._new_result()
        self._lock = threading.Lock()

    def _new_result(self):
        return dict(ok=False, status="not_started", expected_model=self.profile["model"],
                    profile=self.profile["name"], protocol=self.profile["protocol"],
                    command_sent=False, command_may_have_been_sent=False,
                    transfer_completed=False, installation_completed=False,
                    version_verified=False, expected_version=None,
                    certificate_verified=False, hardware_verified=False)

    @property
    def last_result(self):
        """Evidence so far, including after a raised failure; no live mutable view."""
        import copy
        return copy.deepcopy(self._result)

    def _write(self, packet):
        self._result["command_may_have_been_sent"] = True
        written = self.transport.write(packet)
        if type(written) is not int or written != len(packet):
            raise ConnectionError("Firmware transport did not confirm a complete write")
        self._result["command_sent"] = True

    def _from_target(self, info):
        return ((info.get("sender"), info.get("sender_index")) ==
                (self.profile["receiver"], self.profile["receiver_index"]) and
                (info.get("receiver"), info.get("receiver_index")) ==
                (self.profile["sender"], self.profile["sender_index"]))

    def _read_frame(self, timeout=1.0):
        try:
            return read_packet(self.transport, validate_timeout(timeout))
        except (TimeoutError, ValueError):
            return None

    def _command(self, cmd_id, payload=b"", timeout=4.0, retries=3):
        timeout = validate_timeout(timeout)
        if type(retries) is not int or not 1 <= retries <= 10:
            raise ValueError("Firmware command retries must be between 1 and 10")
        sequence = self._next_seq()
        packet = build_packet(
            sender=self.profile["sender"], receiver=self.profile["receiver"],
            sender_index=self.profile["sender_index"],
            receiver_index=self.profile["receiver_index"], cmd_set=0,
            cmd_id=cmd_id, payload=payload, flags=0x40, seq=sequence)
        for _attempt in range(retries):
            # Source retries timed-out complete requests only. A failed/partial
            # write propagates immediately; the engine never resends a suffix.
            self._write(packet)
            end = time.monotonic() + timeout
            while time.monotonic() < end:
                raw = self._read_frame(max(0.001, end - time.monotonic()))
                if not raw:
                    break
                try:
                    parsed = parse_packet(raw)
                except ValueError:
                    continue
                if not self._from_target(parsed) or parsed["cmd_set"] != 0:
                    continue
                if parsed["cmd_id"] == 0x42 and cmd_id != 0x42:
                    # Bounded queue retains installation pushes arriving before
                    # the final command's response.
                    self._pending_frames.append(parsed)
                    self._pending_frames = self._pending_frames[-256:]
                    continue
                if (parsed["cmd_id"] == cmd_id and parsed["seq"] == sequence
                        and parsed["flags"] & 0x80):
                    return parsed
        raise TimeoutError("Firmware command did not receive a matching reply")

    @staticmethod
    def _ack_ok(response):
        payload = response.get("payload", b"") if isinstance(response, dict) else b""
        return bool(payload) and payload[0] in (0x00, 0x06)

    def validate_files(self, paths, *, raw_model_declarations=None):
        """Validate exact model binding without implying signature authenticity.

        For a raw .sig/.fw/.bin with no embedded model, pass a separate mapping
        from its absolute path to {"model_code": "WM232", "sha256": "..."}.
        This is recorded as caller_declared, never manufacturer verification.
        Declarations cannot override conflicting filename/manifest model codes,
        and cannot authorize unlabelled archives. Mixed model packages reject.
        """
        if isinstance(paths, (str, bytes, os.PathLike)):
            raise TypeError("Pass a sequence of firmware paths")
        paths = [os.path.abspath(os.fspath(path)) for path in paths]
        if not paths or len(paths) != len(set(paths)):
            raise ValueError("Select distinct, nonempty firmware files")
        declarations = {os.path.abspath(os.fspath(key)): value
                        for key, value in (raw_model_declarations or {}).items()}
        if set(declarations) - set(paths):
            raise ValueError("Raw model declaration does not match a selected path")
        bindings = []
        for path in paths:
            if not os.path.isfile(path) or os.path.getsize(path) <= 0:
                raise ValueError("Firmware file is missing or empty")
            before = _sha256(path)
            info = inspect_firmware_package(path)
            if info["format"] == "xV4":
                raise ValueError("This update route does not accept xV4 firmware")
            codes = _model_codes(info.get("models", ()))
            wanted = {self.profile["model"]}
            if codes and codes != wanted:
                raise ValueError("Firmware package contains conflicting or mixed model codes")
            embedded = _model_codes(info.get("embedded_models", ()))
            is_archive = zipfile.is_zipfile(path) or tarfile.is_tarfile(path)
            if self.profile["complete_package_only"] and (
                not is_archive or info["format"] != "signed-package" or embedded != wanted
            ):
                raise ValueError("Select the original firmware archive for this aircraft model")
            if embedded == wanted:
                binding = "package_metadata"
            else:
                declaration = declarations.get(path)
                if (is_archive or not path.lower().endswith((".sig", ".fw", ".bin"))
                        or not isinstance(declaration, dict)
                        or str(declaration.get("model_code", "")).upper() != self.profile["model"]
                        or str(declaration.get("sha256", "")).lower() != before):
                    raise ValueError("Model proof is missing; raw modules require an exact model/hash declaration")
                binding = "caller_declared"
            after = _sha256(path)
            if before != after:
                raise ValueError("Firmware changed while metadata was being inspected")
            bindings.append(dict(path=path, sha256=before, model_code=self.profile["model"],
                                 model_binding=binding, certificate_verified=False,
                                 certificate_present=bool(info.get("certificate_present"))))
        self._bindings = bindings
        return paths

    def _transfer_plan(self, paths, module_ids=None):
        if isinstance(module_ids, (str, bytes)):
            raise TypeError("module_ids must be a sequence of four-character IDs")
        selected = {str(value).upper() for value in (module_ids or ())}
        if any(not re.fullmatch(r"[0-9A-F]{4}", value) for value in selected):
            raise ValueError("Each selected module ID must contain exactly four digits")
        hashes = {item["path"]: item["sha256"] for item in self._bindings}
        plan = []
        for path in paths:
            archived = self._archive_plan(path, module_ids=selected)
            if archived:
                plan.extend(dict(archive=path, archive_type=kind, member=name,
                                 name=os.path.basename(name), size=size)
                            for name, size, kind in archived)
            else:
                name = os.path.basename(path)
                if selected and self._module_id_from_name(name) not in selected:
                    raise ValueError("Raw firmware does not identify the selected module")
                plan.append(dict(path=path, name=name, size=os.path.getsize(path),
                                 sha256=hashes[path]))
        if not plan or len({item["name"].lower() for item in plan}) != len(plan):
            raise ValueError("Firmware transfer plan is empty or has duplicate filenames")
        for item in plan:
            if not 0 < item["size"] <= 0xFFFFFFFF or len(item["name"].encode("utf-8")) > 254:
                raise ValueError("Firmware size/name does not fit the source transfer protocol")
        if sum(item["size"] for item in plan) > 0xFFFFFFFF:
            raise ValueError("Firmware transfer exceeds the source 32-bit size field")
        return plan

    def _reconnect_bounded(self, timeout):
        if self.reconnect is None:
            raise RuntimeError("Firmware verification requires a caller reconnect callback")
        replacement = self.reconnect(min(self.profile["reconnect_timeout"], validate_timeout(timeout)))
        if replacement is None or any(not callable(getattr(replacement, name, None))
                                      for name in ("read", "write")):
            raise ConnectionError("Reconnect did not return a bounded transport")
        self.transport = replacement

    def _reboot_and_verify_module(self, expected_version, module_id=None):
        """Source restart/normal-reconnect/version gate with bounded retries."""
        if self.reconnect is None:
            raise RuntimeError("Firmware verification requires a caller reconnect callback")
        if self._restart_sent_after_final_ack:
            delay = self.profile["reboot_settle_delay"]
        elif self._upgrade_final_ack_sent:
            delay = self.profile["post_install_transition_delay"]
        else:
            try:
                self._send_restart_command()
            except (OSError, ConnectionError):
                # The aircraft can have left the transport after its final push.
                pass
            delay = self.profile["reboot_settle_delay"]
        time.sleep(delay)
        self._reconnect_bounded(self.profile["reconnect_timeout"])

        def verify_once():
            deadline = time.monotonic() + self.profile["version_verify_timeout"]
            last_version = None
            while time.monotonic() < deadline:
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    break
                try:
                    last_version = self._read_profile_module_version(timeout=min(5.0, remaining))
                    if last_version == expected_version:
                        return
                except (OSError, ConnectionError, TimeoutError):
                    pass
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    break
                try:
                    self._reconnect_bounded(min(60.0, remaining))
                except (OSError, ConnectionError, TimeoutError):
                    pass
                time.sleep(min(2.0, max(0.0, deadline - time.monotonic())))
            raise RuntimeError("Installed firmware version was not verified: expected=%s observed=%s" %
                               (expected_version, last_version))

        verify_once()
        if self.profile.get("restart_after_verify") and not self._restart_sent_after_final_ack:
            self._send_restart_command()
            time.sleep(self.profile["reboot_settle_delay"])
            self._reconnect_bounded(self.profile["reconnect_timeout"])
            verify_once()
        self._result["version_verified"] = True
        self.progress(100, "Installed firmware version verified")

    def flash(self, paths, dry_run=False, module_ids=None, *, raw_model_declarations=None):
        """Plan or run one ordinary firmware update; failures raise with evidence.

        dry_run performs only local file reads. Successful execution requires an
        actual installation final; byte transfer alone never returns ok=True.
        If the transferred upgrade-center module has an expected version, a
        caller reconnect callback and matching post-install readback are required.
        The caller must verify physical aircraft identity before invoking this
        method; package model matching does not query or prove device identity.
        """
        if not self._lock.acquire(blocking=False):
            raise RuntimeError("A firmware session is already running on this instance")
        self._result = self._new_result()
        try:
            if module_ids and self.profile["complete_package_only"]:
                raise ValueError("This aircraft profile requires the complete package")
            paths = self.validate_files(paths, raw_model_declarations=raw_model_declarations)
            plan = self._transfer_plan(paths, module_ids=module_ids)
            display = [item["name"] for item in plan]
            total_size = sum(item["size"] for item in plan)
            verify_module = self.profile.get("verify_module_id") or self._module_id_for_receiver(self.profile["receiver_wire"])
            expected = self._expected_version_from_package(paths, display, verify_module)
            if self.profile.get("verify_module_id") and not expected:
                raise ValueError("The trial model requires its upgrade-center target version before transfer")
            self._post_verify_module, self._post_verify_expected = verify_module, expected
            self._post_verify_required = bool(expected)
            self._pending_frames.clear()
            self._upgrade_final_ack_sent = self._restart_sent_after_final_ack = False
            offset = 0
            modules = []
            for item in plan:
                modules.append(dict(name=item["name"], offset=offset, stored_size=item["size"],
                                    kind="package-config" if self._is_package_config_name(item["name"]) else "firmware-module"))
                offset += item["size"]
            self._result.update(status="planned", files=display, total_size=total_size,
                                modules=modules, model_bindings=self._bindings,
                                expected_version=expected, verification_module=verify_module,
                                version_verification_required=bool(expected))
            if dry_run:
                self._result.update(ok=True, dry_run=True)
                return self.last_result
            if self._post_verify_required and self.reconnect is None:
                raise ValueError("A caller-owned reconnect callback is required before transfer")
            if any(not callable(getattr(self.transport, name, None)) for name in ("read", "write")):
                raise TypeError("Firmware transfer requires bounded read() and write()")
            drain = getattr(self.transport, "drain_input", None) or getattr(self.transport, "reset_input_buffer", None)
            if not callable(drain):
                raise TypeError("Firmware transport requires an input drain before a session")
            with tempfile.TemporaryDirectory(prefix="osdss_firmware_") as temp_root:
                files = self._materialize_plan(plan, temp_root)
                if any(_sha256(item["path"]) != item["sha256"] for item in self._bindings):
                    raise ValueError("Firmware changed before transfer")
                drain()
                self._result["status"] = "running"
                if self.profile["protocol"] in ("legacy-air2", "legacy-mini"):
                    self._flash_legacy(files, total_size)
                else:
                    self._flash_modern(files, total_size)
                if not self._result["installation_completed"]:
                    raise RuntimeError("Transfer ended without verified installation final")
                if self._post_verify_required:
                    self._reboot_and_verify_module(expected, verify_module)
            self._result.update(ok=True, status="installed", dry_run=False)
            return self.last_result
        except Exception as exc:
            self._result.update(ok=False, status="failed", error=str(exc))
            raise
        finally:
            self._lock.release()


def _sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _model_codes(values):
    return {code.upper() for value in values for code in re.findall(
        r"(?i)(?<![a-z0-9])(?:wm|wa)[0-9]{3,4}[a-z0-9]*(?![a-z0-9])", str(value))}
