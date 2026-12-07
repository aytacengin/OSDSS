# USB Bridge for remote drone connections

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/usb-bridge.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/usb-bridge.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/usb-bridge.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/usb-bridge.ar.md)

</div>

USB Bridge connects a customer’s selected USB drone to the technician’s computer through USB Nexus. The technician then uses OSDSS’s existing device detection and service controls. It is connection infrastructure; it does not add a new calibration engine or change a model’s supported operations.

The integration targets **USB Nexus 1.1.3**, source revision `5607c00f30049df88dad6d1fbc92449eb50ff681`. OSDSS communicates with its local service through the official JSON API command. Computer pairing and the encrypted USB connection remain USB Nexus responsibilities. AirForge binaries or modified services are not required.

<!-- customer-preview:start -->
![Customer connection wizard — English](images/usb-bridge/customer-en.png)

Offline preview of the first step, rendered with the same Qt widgets used by `customer.exe`.
<!-- customer-preview:end -->


## Requirements on both computers

- Windows x64, the USB Nexus service and its appropriate USB drivers. Run the unchanged upstream installer explicitly: the customer shares devices with the server role; the technician uses remote devices with the client role. Copying `customer.exe` alone does not install these prerequisites.
- Internet access from both computers. The customer launcher exposes a local forwarding endpoint through a temporary Cloudflare tunnel; the connection code contains its address and a random access token. The technician’s local forwarder carries the USB Nexus TLS connection over WSS. No manually opened router port or cPanel service is required. Tunnel availability depends on Cloudflare; this is not a permanent short numeric customer ID.
- The customer’s drone connected by USB. The customer list is restricted to DJI USB vendor ID `0x2ca3`; this identifier is a filter, not proof of the aircraft model. OSDSS still reads and checks model identity before service operations.

The build produces `customer.exe` with embedded runtime components and a separate `licenses/` and `corresponding-source/` directory. Distribute the complete folder so recipients receive the original notices and corresponding source. The USB support installer only runs after an explicit setup action; administrator approval or a restart may be required.

## Connect a customer and technician

1. The customer opens `customer.exe`, chooses a language and connects the drone by USB. The small guided window shows one step at a time. Use **Continue** to proceed; if USB support is missing, the setup step offers the bundled installer explicitly.
2. If one DJI USB device is found, it is selected automatically. If more than one is found, the customer chooses the intended drone before continuing. No device is shared at this step.
3. The next step creates a private connection code. The customer copies it and sends it to the intended technician. Do not paste the code into public issues or logs.
4. The technician opens the USB Bridge section inside OSDSS, enters the code and requests a connection. The customer window advances to the incoming technician request and its verification code.
5. Both people compare the verification code. The customer uses **Approve and share drone** to accept the matching request and grant that technician access to the selected drone in one explicit action. The access list contains that technician’s fingerprint; other local USB devices are not shared automatically.
6. The technician refreshes the remote list and connects the shared drone. The actual attachment status is shown separately from waiting or connecting. The customer window shows the current session state and **End connection**.
7. The technician returns to the service workspace and runs OSDSS device detection. Existing model checks and confirmations for writes or movement still apply. Pairing, USB attachment and a completed drone service operation are separate states.

Use **End connection** in the customer window or **End session** in OSDSS after stopping active drone service operations. Normal cleanup closes the tunnel and attempts to revoke this session’s shares and attachments. Existing trusted peers are retained. A forced termination can leave USB Nexus service state behind; if cleanup cannot be confirmed, inspect shared devices and attachments in USB Nexus. Keep the customer window and OSDSS open during use. The technician can switch between OSDSS modules without ending the USB session. Connection codes expire after one hour; generate a new code for a new connection after expiry.

## What the connection proves

A successful pairing means the computers have established trust. An attached USB device means that the USB Nexus connection is established. Neither is evidence that calibration, firmware installation or another drone operation succeeded. Those results come from the corresponding OSDSS service log.

Software checks cover the integration contract and failure handling. A separate check used two unchanged USB Nexus demo services with temporary identities over loopback TLS: matching-code approval, access denial before sharing, selected-peer access, simulated USB attachment, detachment and revocation were verified. This did not install drivers or operate a physical USB device. A two-computer test with a physical DJI drone is still required for model/firmware compatibility. A network interruption or a drone changing its USB mode can break the connection; do not interpret a missing completion result as success.

Local WebSocket forwarding tests also passed. The public Cloudflare roundtrip was not verified in the test environment because its certificate chain was not trusted; certificate verification was not disabled. Public Internet transport and physical-drone service still require end-to-end validation.

## Run and build from source

From the repository root with the pinned Windows build environment, prepare verified dependencies and build the customer application. `--offline` requires the complete verified cache; it does not download files. Output: `.test-output/usb-bridge-client/customer.exe`. The dependency lock, build scripts and source remain in GitHub; test distributions are listed in [Releases](https://github.com/aytacengin/OSDSS/releases).

```powershell
python -m pip install -r tools/windows-build-requirements.txt
python tools/prepare_usb_bridge.py
python tools/build_usb_bridge_client.py --offline
```

```powershell
python apps/usb-bridge-client/main.py --language en
python apps/usb-bridge-client/main.py --self-check --language en
```

## Source and licenses

[USB Nexus source](https://github.com/inversa-bilisim/usb-nexus/tree/5607c00f30049df88dad6d1fbc92449eb50ff681) is licensed under GPL-3.0-or-later. The dependency lock records the selected upstream package and hashes. Its original source archive and notices accompany the customer distribution. Driver components retain their own upstream notices. [Third-party notices](../THIRD_PARTY_NOTICES.md).

[Interface guide](../examples/reference-ui/README.md) · [Connection architecture](architecture.md)

[coder: aytacengin](https://github.com/aytacengin/OSDSS)
