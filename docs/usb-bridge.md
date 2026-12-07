# USB Bridge for remote drone connections

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/usb-bridge.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/usb-bridge.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/usb-bridge.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/usb-bridge.ar.md)

</div>

USB Bridge connects the customer's selected USB drone to the technician's OSDSS service workspace. **The customer runs the single `customer.exe` file; the technician uses the main OSDSS application.** Customer approval and access to the selected drone remain required.

The bundled USB Nexus 1.1.3 CLI supplies the paired USB transport through its local JSON API. OSDSS provides the interface, dependency setup and temporary Internet transport. Users do not operate a separate USB Nexus desktop. This is connection infrastructure; it adds no calibration engine or hardware compatibility claim.

<!-- customer-preview:start -->
![OSDSS customer connection mode — English](images/usb-bridge/customer-en.png)

Offline preview of the customer connection wizard, using the same Qt widgets packaged in `customer.exe`.
<!-- customer-preview:end -->

If Windows requests a restart during technician setup, the USB Bridge panel pauses setup and pairing. Restart the technician computer, reopen OSDSS, and choose **Prepare USB support** to continue.

## Requirements and first setup

The technician download and copy-link buttons use [djiservicetool.com/api/download/customer.exe](https://djiservicetool.com/api/download/customer.exe). The EXE is served directly by djiservicetool.com, without a GitHub redirect. Send this link to the customer, who downloads and opens the single file. On first use, choose **Prepare and continue** and complete any Windows approval or requested restart.

- With the alpha.8 build format, the technician runs one `OSDSS-Service-Test.exe`, with application DLLs, assets, sources, licenses and metadata embedded. The customer runs the separate `customer.exe` connection wizard. Windows USB driver/service setup is still required on each computer for its role.
- The customer downloads and opens `customer.exe` directly. The technician starts `OSDSS-Service-Test.exe` normally and opens USB Bridge.
- Choose **Prepare** to set up the bundled USB support explicitly. OSDSS manages the necessary USB service, driver and Microsoft runtime components; Windows administrator approval or a restart may be required. Copying the executable alone does not install drivers.
- Alpha.6 lists every USB device reported by USB Nexus without a DJI vendor filter. Select the device explicitly, even when only one is listed; Refresh reloads the list. A missing selection never switches to another device. USB serial adapters may appear as their underlying USB device; a COM port alone is not a shareable USB device. Windows devices absent from the USB Nexus inventory cannot be shared through this list. Device listing does not establish DJI service compatibility. Sharing still requires approval of the selected technician.

Both modes have 12 interface languages: `en`, `tr`, `zh`, `hi`, `ar`, `de`, `fr`, `it`, `ru`, `sw`, `th` and `zh_tw`. GitHub documents have five languages. Third-party setup messages may retain their original language.

## If the customer keeps waiting

Prepare USB support on **both computers** before requesting a connection: the customer needs the USB Nexus server role, and the technician needs the client role plus the Windows USB import driver. Creating a customer connection code does not confirm that the technician's support is ready. On the code-sharing step, the customer's waiting message means no pairing request has arrived yet; it does not prove that the Internet tunnel is connected to the technician.

If the technician sees `setup_required`, the local preparation check has blocked the pairing request. Choose **Prepare USB support**, complete any Windows approval and requested restart, then refresh the status and request the connection again. Reuse the entered code only while it remains valid; otherwise ask the customer to create a new one. After the request arrives, compare the verification codes and obtain customer approval, then explicitly select and attach the shared USB device.

Alpha.8 restores the setup and retry controls when preparation fails before pairing starts. The panel no longer leaves that failed attempt marked as an active session, and it preserves the entered code and the error message. This correction does not approve a customer request or attach a device automatically.

## Different Internet connections

Customer mode opens an outgoing temporary Cloudflare tunnel to its local forwarding endpoint. The private connection code contains the tunnel address and a random access token. OSDSS on the technician computer forwards the USB Nexus TLS connection over WSS. The customer mode is the component that provides this outgoing path; installing stock USB Nexus alone does not provide generic NAT/CGNAT traversal.

This design does not require a manually forwarded router port or a cPanel service. It requires working outbound Internet access and availability of the Cloudflare tunnel service. It is not a permanent short numeric customer ID. Certificate verification remains enabled. Keep connection codes private; never include them in public issues or operation logs.

## Connect and finish

1. In customer mode, connect the drone and choose **Prepare and continue**. Complete any Windows setup approval.
2. Choose the device to share, even if only one is listed.
3. Create the temporary code and send it privately to the technician.
4. In the main OSDSS USB Bridge panel, the technician enters the code and requests a connection.
5. Compare the verification code on both screens. The customer approves the matching request and grants that technician access to the selected drone.
6. The technician refreshes the remote list and attaches the shared device. The panel distinguishes waiting, connecting and attached states.
7. Return to the service workspace, refresh the COM and USB/LibUSB list, select the intended endpoint and choose **Connect**. Only that endpoint is queried for model and firmware. Existing checks and confirmations for writes or movement still apply.

The default desktop interface lists all available COM and USB/LibUSB connections. Listing or refreshing performs discovery only; it does not send model or firmware queries. Select the exact connection and choose **Connect** to query only that device's model and firmware and match its identity against the 59-profile catalog. A disconnected or missing selection does not fall back to another device. Listing a connection does not establish device support; selecting it does not verify its physical identity or remote origin, or authorize writes or movement.

On the technician computer, refresh the service workspace's connections, select the intended COM or USB/LibUSB endpoint and choose **Connect**. Only that selected endpoint is queried. A **Verified remote connection** label requires supporting bridge-origin evidence; manual selection alone is insufficient, and an unverified origin is shown as **Source not verified**. Losing the connection never switches the target to another device.

Advanced calibration still requires the separate existing controller relay at `127.0.0.1:40007`; selecting a COM/LibUSB connection or using USB Bridge does not create that relay. Flashing or a mode change can alter the USB PID, interface or COM locator. Automatic continuation across those changes is not promised: refresh the list, select the returned connection explicitly and check its identity before a further operation. Remote transport availability does not establish that every service module works remotely or that a model/firmware combination is hardware-verified.

Stop active drone operations before ending the connection. **End connection** in customer mode or **End session** in the technician panel closes the tunnel and attempts to revoke this session's shares and attachments. Trusted peer records remain. Keep the customer mode open throughout the session; the technician can switch OSDSS modules without ending it. Codes expire after one hour.

Forced termination can leave native USB service state behind. If cleanup is not confirmed, inspect the connection state before starting another session. A lost completion message is not proof that a drone operation succeeded.

## Verification and current limits

Automated checks cover API handling, local TLS pairing, selected-peer access, binary stream transfer and cleanup. Two native USB Nexus demo processes verified pairing and simulated attachment lifecycle; these are not real-device tests.

Recorded validation for source `d3f3c0674adce2de23f32d22dc60b3e906ad310d` includes the frozen main EXE self-check and all 12 customer-mode language checks. In Windows Sandbox, the production Python `CustomerTunnel` and `TechnicianTunnel` code completed **five public WSS roundtrips, totalling 196,896 payload bytes**, with normal TLS certificate verification; all payloads matched and both forwarding processes stopped. This is production Python transport evidence, beyond the earlier separate .NET probe, but it is not native USB transfer or a drone operation.

Setup was also exercised with that package. Microsoft's Visual C++ Minimum and Additional components first installed in **242 seconds**; the helper's former 180-second timeout was corrected to 600 seconds. With Visual C++ 14.52 already installed in the same Sandbox guest, the main EXE's server setup helper returned **exit 0 in 4.01 seconds**. The first signed client-driver installation returned 3010 for a normal restart; after restarting without manually changing the restart marker, the client helper returned **exit 0 in 1.90 seconds**, and `usbnexus`, `VBoxUSBMon`, `usbip2_ude` and `usbip2_filter` were Running. No USB Nexus desktop or NSIS setup GUI opened. Because the Sandbox display was unresponsive, setup was invoked through the main EXE's command entry point from the normal Windows login session; the GUI setup-click path was not exercised.

These recorded d3f3c067 results describe the earlier setup and tunnel components; they are not validation of the new single-file customer distribution or its current setup coordinator. Each release records its own frozen-EXE and setup checks separately. An earlier virtual USB fixture passed five WinUSB transfers totalling 4,450 bytes, but USB Nexus did not list that imported device. Native USB transfer, physical DJI operations and model/firmware compatibility remain unverified. Pairing, installation, USB attachment and a completed service operation are distinct results.

## Deploy the customer download route

Upload the verified `customer.exe` and `customer-build-manifest.json` from the same build to GitHub Releases and `/public_html/api/download/`. Upload `server/download/.htaccess` to that directory as well. The site serves the actual EXE over HTTPS; PHP is not required. Remove the obsolete `customer.php` redirect when migrating.

For each release, upload both copies in the same publication session. Stage the new server EXE under a temporary name, then rename it to `customer.exe` after upload completes so an incomplete transfer does not replace the live download. There is no automatic GitHub-to-cPanel sync: both uploads and their verification are required.

Verify the website returns HTTP 200 without a Location header, download the complete file, and compare its size and SHA-256 against the build manifest and GitHub asset. Do not announce completion until both match. Existing site hotlink/User-Agent rules still apply; use a normal browser or the OSDSS-Digitech release verification client.

## Run and build from source

The build machine needs Windows x64, Python 3.11 and 7-Zip. 7-Zip is used only to extract the verified upstream installer during the build; customers do not need it. For a custom location, use `python tools/prepare_usb_bridge.py --seven-zip ABSOLUTE_PATH_TO_7Z_EXE`.

From the repository root, prepare the pinned dependencies and build the main Windows package:

```powershell
python -m pip install -r tools/windows-build-requirements.txt
python tools/prepare_usb_bridge.py
python tools/build_windows.py
```

Build the customer EXE after preparing the pinned dependencies above. Replace `FULL_COMMIT_SHA` with the exact 40-character source revision. Only the resulting `customer.exe` is needed on the customer computer:

```powershell
python tools/build_usb_bridge_customer.py --offline --source-commit FULL_COMMIT_SHA --version 0.1.0-alpha.8 --output-dir .test-output/usb-bridge-customer
```

`.test-output/usb-bridge-customer/dist/customer.exe`

Run the customer wizard directly from its source entry point:

```powershell
python apps/usb-bridge-customer/main.py --language en
python apps/usb-bridge-customer/main.py --self-check customer-check.json --language en
```

Alpha.8 uses one `OSDSS-Service-Test.exe` for the main technician application and one separate `customer.exe` for the customer connection wizard. The customer EXE embeds `customer-package.json` and `customer-compliance.zip`, including application sources, license notices and the required upstream source archive. Optional export: `customer.exe --export-compliance customer-compliance.zip`; an existing file is not overwritten. Companion source, compliance and build-manifest downloads are not required to run the customer application. Available artifacts are listed in [Releases](https://github.com/aytacengin/OSDSS/releases).

## Source and notices

The integration targets USB Nexus 1.1.3 at source revision `5607c00f30049df88dad6d1fbc92449eb50ff681`. Its unmodified CLI and complete upstream source retain GPL-3.0-or-later notices. The USB drivers, usbip-win2, cloudflared and Microsoft runtime retain their respective vendor licenses. AirForge binaries and modified services are not required.

[Third-party notices](../THIRD_PARTY_NOTICES.md) · [Interface guide](../examples/reference-ui/README.md) · [Connection architecture](architecture.md)

[coder: aytacengin](https://github.com/aytacengin/OSDSS)

## DNS and virtual-device troubleshooting

On 2026-12-07, the test Sandbox's DNS returned the router address `192.168.1.1` for a temporary tunnel hostname. The router then presented a ZTE certificate, which TLS correctly rejected. Querying Cloudflare DNS returned public tunnel addresses. Changing only the Sandbox adapter to `1.1.1.1` / `1.0.0.1` and clearing its DNS cache resolved this test-network fault; host and router settings were unchanged. Do not disable certificate verification or trust the router certificate to work around this symptom. A new temporary hostname may also take a short time to resolve.

The unchanged published alpha.6 transport then passed two fresh single-Sandbox tests and one host-Windows-to-Sandbox test through the public WSS tunnel. Each imported the synthetic USB/IP device with the signed Windows driver and verified five WinUSB echo transfers, totaling 4,450 bytes per test. Detach and tunnel cleanup completed. These tests used the test fixture as the USB source, not Nexus physical-device export or Nexus pairing; they do not verify two physical computers on different Internet connections or drone service operations. The deliberate short header probe also recorded a connection-reset diagnostic; the subsequent native import and all echo transfers passed.

USB Nexus 1.1.3 deliberately excludes devices already imported through `usbip2_ude` from its local share list to avoid recursive sharing. A synthetic USB/IP device appearing in Windows therefore does not mean Nexus can export it again. This test did not remove that exclusion. No new EXE was required for the DNS correction.

### Nexus pairing integration test — 2026-12-07

A later test in one Windows Sandbox used two isolated USB Nexus 1.1.3 identities with the upstream `--demo` USB backends. The technician used the published alpha.6 main EXE; the customer used the unchanged OSDSS customer panel in a clearly labelled test launcher, whose API runner selected a separate local named pipe. OSDSS's offline preview mode was not used. The public WSS tunnel carried the real Nexus pairing and device-access protocol. Matching verification codes appeared on both screens; customer approval shared only the selected simulated Cruzer Blade out of four available test devices. The main OSDSS panel requested attachment and Nexus reported `attached`; the customer showed the technician as connected. Independent API reads confirmed mutual trust, distinct identities and access restricted to that one technician. Customer disconnect revoked the share; ending the technician session removed the attachment. Both test daemons were stopped and the normal Sandbox service restored. This verifies pairing, selection, access control and UI lifecycle, not physical USB export/import, drone commands, two physical PCs or the complete published customer.exe package. No host reboot or driver installation was needed for this isolated test.
