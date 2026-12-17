# U2 — NiceRF SA818S pad 19

**17 December 2026 | Open — hold fabrication and stencil release**

NiceRF’s SA818S v1.8 datasheet (pp. 10–11) lists pins 1–18 only. Its downloadable top-side CAD uses the internal name SA808A and includes a 6.30 × 6.10 mm copper land numbered 19. The electrical pin list in that package does not assign it a function.

The routed PCB includes pad 19 with a solder-mask opening, no assigned net and no paste aperture. This is provisional, not a confirmed no-connect. Paste apertures are also omitted for pads 1–18. The latest PCB DRC found no active violations or opens; it cannot establish the intended function of an undocumented pad.

## Questions for NiceRF

- Does the SA808A-labelled CAD apply to the intended SA818S variant and revision? Please supply the approved top-view land pattern.
- What is pad 19 for? Omit it, leave it isolated, or connect it to GND or another net? Specify the mask opening, any vias and any keepout.
- Should pad 19 receive solder paste? If so, specify coverage, aperture pattern and stencil thickness. Confirm the stencil openings for pads 1–18 as well.

## Follow-up

An inquiry to sales@nicerf.com was drafted, not sent by the assistant. No manufacturer reply has been recorded. Before release, record NiceRF’s written guidance, update the footprint and PCB as needed, inspect the copper, mask and paste outputs, rerun DRC, and refresh the fabrication order revision.

[SA818S v1.8 datasheet](https://www.nicerf.com/pdf/sa818s-1w-embedded-walkie-talkie-module-v1.8.pdf) · [NiceRF CAD package](https://www.nicerf.com/upload/20240508/15920bc3c0d003841f4af8edad4e7b29.zip)
