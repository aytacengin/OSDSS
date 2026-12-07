"""Ordinary firmware update settings for the listed aircraft.

Source: Moduller/cihaz_profilleri.py:_firmware_profile/FIRMWARE_PROFILE_SPECS,
SHA256 2e04a9dfda5cccbd2b45e38b77878c76afdc054985a2aca3ffb200255b476ba8.
Model-specific routing is retained. OSDSS does not inherit its verified
label. No generic model/name fallback or mutable public configuration is exposed.
"""

from types import MappingProxyType

_MODELS = {
    "WM231": ("DJI Air 2", "legacy-air2", 0x28),
    "WM232": ("DJI Air 2S", "legacy-air2", 0x28),
    "WM162": ("DJI Mini 3 Pro", "modern", 0x48),
    "WA140": ("DJI Mini 4 Pro", "modern", 0x48),
    "WM1615": ("DJI Mini 2 SE", "legacy-mini", 0x01),
    "WM163": ("DJI Mini 3", "legacy-mini", 0x01),
    "WM2605": ("DJI Mavic 3 Classic", "modern", 0x4F),
    "WM260": ("DJI Mavic 3", "modern", 0x4F),
    "WM261": ("DJI Mavic 3 Pro", "modern", 0x4F),
    "WM1605": ("DJI Mini SE", "legacy-mini", 0x01),
    "WM160": ("DJI Mavic Mini", "legacy-mini", 0x01),
    "WM161": ("DJI Mini 2", "legacy-mini", 0x01),
    "WA1617": ("DJI Mini 4K", "legacy-mini", 0x01),
    "WM265E": ("DJI Mavic 3 Enterprise", "modern", 0x4F),
    "WM265T": ("DJI Mavic 3 Thermal", "modern", 0x4F),
    "WM265M": ("DJI Mavic 3 Multispectral", "modern", 0x4F),
    "WM630": ("DJI Inspire 3", "modern", 0x47),
    "WM170": ("DJI FPV", "modern", 0x48),
    "WM169": ("DJI Avata", "modern", 0x48),
    "WA233": ("DJI Air 3", "modern", 0x48),
    "WA234": ("DJI Air 3S", "modern", 0x48),
    "WA150": ("DJI Mini 5 Pro", "modern", 0x48),
    "WA141": ("DJI Flip", "modern", 0x48),
    "WA521": ("DJI Neo", "modern", 0x48),
    "WA020": ("DJI Neo 2", "modern", 0x48),
    "WA520": ("DJI Avata 2", "modern", 0x48),
}
FIRMWARE_MODELS = tuple(_MODELS)
_RAW_MODULE_MODELS = frozenset({
    "WM231", "WM232", "WM162", "WA140", "WM1615", "WM163", "WM2605", "WM260", "WM261", "WM1605",
})


def firmware_profile_for(expected_model: str):
    """Return immutable reference settings for an exact aircraft model code."""
    if not isinstance(expected_model, str) or expected_model.upper() not in FIRMWARE_MODELS:
        raise ValueError("No firmware update profile for this aircraft model")
    model = expected_model.upper()
    name, protocol, receiver = _MODELS[model]
    legacy = protocol != "modern"
    profile = dict(
        model=model, name=name, codes=(model,), protocol=protocol,
        complete_package_only=model not in _RAW_MODULE_MODELS,
        sender=0x0A, sender_index=3 if model in ("WM170", "WM169") else 1, receiver=receiver & 0x1F,
        receiver_index=receiver >> 5, receiver_wire=receiver,
        max_block=980, raw_chunk_batch=5, libusb_raw_chunk_batch=5,
        install_status=True, install_timeout=1200.0, verify_after_install=True,
        reboot_after_install=True, reboot_settle_delay=5.0, reconnect_timeout=240.0,
        version_verify_timeout=120.0, install_silence_reconnect=20.0,
        upgrade_final_ack=not legacy, upgrade_final_ack_required=not legacy,
        final_ack_restart_delay=0.25, post_install_transition_delay=8.0,
        restart_after_verify=True, strict_command_reply=True,
        strict_cfg_checksum=True, hardware_verified=False,
    )
    if model in ("WM1615", "WM163", "WM2605"):
        profile.update(include_cfg_sig=True, preserve_archive_order=True)
    if model == "WM163":
        profile.update(initial_seq=12322, pending_install_reply=b"\xf7")
    if model == "WM2605":
        profile.update(enter_retries=10)
    if model == "WM1605":
        profile.update(include_cfg_sig=True)
    if model == "WM162":
        profile.update(enter_retries=10, transfer_bytes_per_second=4 * 1024 * 1024,
                       include_cfg_sig=True, manifest_transfer_order=True,
                       final_success_codes=(0x00, 0x06, 0xF5, 0xE0),
                       finalize_delay=1.0, restart_on_final_ack=True,
                       restart_after_verify=False, verify_module_id="0802")
    return MappingProxyType(profile)
