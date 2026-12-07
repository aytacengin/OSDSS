# USB Bridge for remote drone connections

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/usb-bridge.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/usb-bridge.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/usb-bridge.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/usb-bridge.ar.md)

</div>

USB Bridge connects the customer's selected USB drone to the technician's OSDSS service workspace. **Both roles use the same OSDSS executable.** Customer mode is a small connection wizard; technician mode is the existing service application. A separate `customer.exe` is not distributed.

The bundled USB Nexus 1.1.3 CLI supplies the paired USB transport through its local JSON API. OSDSS provides the interface, dependency setup and temporary Internet transport. Users do not operate a separate USB Nexus desktop. This is connection infrastructure; it adds no calibration engine or hardware compatibility claim.

<!-- customer-preview:start -->
![OSDSS customer connection mode — English](images/usb-bridge/customer-en.png)

Offline preview of the customer mode, rendered with the same Qt widgets used by the main OSDSS executable.
<!-- customer-preview:end -->

## Requirements and first setup

The technician's USB Bridge panel offers **Download customer package** and **Copy download link**. Both use the GitHub Release ZIP for this OSDSS version, so the customer receives the matching package. Send the copied link to the customer: they download and extract the complete ZIP, then open `OSDSS Customer Mode.cmd`. Keep the main EXE, `_internal`, licenses and accompanying files together. There is no separate `customer.exe`.

- Use the complete Windows x64 OSDSS package on both computers. Keep the executable, `_internal`, licenses and accompanying files together.
- The customer opens `OSDSS Customer Mode.cmd`, which starts `OSDSS-Service-Test.exe --customer`. The technician starts `OSDSS-Service-Test.exe` normally and opens USB Bridge.
- Choose **Prepare** to set up the bundled USB support explicitly. OSDSS manages the necessary USB service, driver and Microsoft runtime components; Windows administrator approval or a restart may be required. Copying the executable alone does not install drivers.
- Connect the customer's DJI drone by USB. The device list filters DJI USB vendor ID `0x2ca3`; this identifies a candidate, not a verified aircraft model. OSDSS still checks actual model identity before service operations.

Both modes have 12 interface languages: `en`, `tr`, `zh`, `hi`, `ar`, `de`, `fr`, `it`, `ru`, `sw`, `th` and `zh_tw`. GitHub documents have five languages. Third-party setup messages may retain their original language.

## Different Internet connections

Customer mode opens an outgoing temporary Cloudflare tunnel to its local forwarding endpoint. The private connection code contains the tunnel address and a random access token. OSDSS on the technician computer forwards the USB Nexus TLS connection over WSS. The customer mode is the component that provides this outgoing path; installing stock USB Nexus alone does not provide generic NAT/CGNAT traversal.

This design does not require a manually forwarded router port or a cPanel service. It requires working outbound Internet access and availability of the Cloudflare tunnel service. It is not a permanent short numeric customer ID. Certificate verification remains enabled. Keep connection codes private; never include them in public issues or operation logs.

## Connect and finish

1. In customer mode, connect the drone and choose **Prepare and continue**. Complete any Windows setup approval.
2. One DJI USB candidate is selected automatically. If several are present, choose the intended drone. Nothing is shared merely by detecting it.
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

These results belong to the recorded d3f3c067 package and the unchanged setup/tunnel components, not to physical-device validation of the new manual-selection interface. An earlier virtual USB fixture passed five WinUSB transfers totalling 4,450 bytes, but USB Nexus did not list that imported device. Native USB transfer, physical DJI operations and model/firmware compatibility remain unverified. Successful pairing, service setup, USB attachment and a completed drone service operation are distinct results.

## Run and build from source

The build machine needs Windows x64, Python 3.11 and 7-Zip. 7-Zip is used only to extract the verified upstream installer during the build; customers do not need it. For a custom location, use `python tools/prepare_usb_bridge.py --seven-zip ABSOLUTE_PATH_TO_7Z_EXE`.

From the repository root, prepare the pinned dependencies and build the main Windows package:

```powershell
python -m pip install -r tools/windows-build-requirements.txt
python tools/prepare_usb_bridge.py
python tools/build_windows.py
```

Open customer mode directly from the same source entry point:

```powershell
python examples/reference-ui/main.py --customer --language en
python examples/reference-ui/main.py --customer --self-check customer-check.json --language en
```

The main package includes the USB support payload and cloudflared for customer mode, original notices, source archives and a build manifest. Distribute the complete package. Available test packages are listed in [Releases](https://github.com/aytacengin/OSDSS/releases).

## Source and notices

The integration targets USB Nexus 1.1.3 at source revision `5607c00f30049df88dad6d1fbc92449eb50ff681`. Its unmodified CLI and complete upstream source retain GPL-3.0-or-later notices. The USB drivers, usbip-win2, cloudflared and Microsoft runtime retain their respective vendor licenses. AirForge binaries and modified services are not required.

[Third-party notices](../THIRD_PARTY_NOTICES.md) · [Interface guide](../examples/reference-ui/README.md) · [Connection architecture](architecture.md)

[coder: aytacengin](https://github.com/aytacengin/OSDSS)
