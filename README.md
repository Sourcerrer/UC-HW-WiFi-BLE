# UC-HW-WiFi-BLE — Wi-Fi + BLE module hardware

The Wi-Fi + BLE module of the Universal Controller family, in the 45 mm housing. The repo holds more than one design: each design has its own folder with its spec, BOM, mechanical CAD and production notes. The shared library `lib/` sits at the top and serves every design.

Requirements live in the umbrella repo `Universal-Controller_Hardware`, in `docs/arch/docs/01_Requirements_PRD.md` (WB-1 to WB-8); the shared interfaces (stack bus, 4G UART link, battery socket, power stage, enclosure family) in `docs/arch/docs/02_Specifications.md`.

## Designs

| Folder | Design | Status |
|---|---|---|
| [esp32-c6/](esp32-c6/README.md) | ESP32-C6-WROOM-1-N8: simple low-cost version (4 DI, 4 DO with current measurement, RS-485, CAN or 2 AI, on-board antenna); older full-IO spec and brochure still to update | Schematic drawn, BOM V0.2 |
| *(to follow)* | Alternative Wi-Fi + BLE design | Not started |

## Folders

| Folder | Contents |
|---|---|
| `lib/` | Shared library `UC-HW-Lib` (git submodule, pinned), used by every design |
| `<design>/docs/` | Design spec: block diagram, pin maps, calculations, power budget, design reviews; `marketing/` for customer documents |
| `<design>/bom-src/`, `<design>/bom/` | BOM sources (parts, prices) and the issued BOMs per version |
| `<design>/tools/` | Generators (BOM) |
| `<design>/mech/` | build123d (Python) sources for cut-outs, front label and fit check; exports STEP / DXF / PDF / PNG |
| `<design>/production/` | Production guidelines: fab notes, assembly, programming, test, QC, labelling, packaging |
| `<design>/fab/` | Generated fab outputs — not in git; zipped into each release |

## Getting it

    git clone --recurse-submodules <repo URL>

Inside the umbrella repo it is checked out at `modules/wifi-ble/`.

## Releases

Each board has its own revision letter (A, B, …) in its title block and on its silkscreen, and its own git tag per fab release (`<board>-rev-<letter>`), with the fab zip attached. Release notes state the minimum firmware version.
