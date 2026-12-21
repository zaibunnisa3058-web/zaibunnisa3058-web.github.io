# WR01 • Thermal fit and axial leakage in a pump wear ring

[Study and video](https://zaibunnisa3058-web.github.io/projects/ring/) · [A3 drawings](drawing.pdf) · [Free components](free.step) · [Installed model](fitted.step)

How much room can a pump wear ring leave around the rotor before too much water leaks through? This sizing study models a stationary water test using assumed targets and material properties. Applying the result to a running pump requires a review of speed, wear, alignment, corrosion, pressure and material limits.

## Design decision

A press fit reduces the free bore of a stationary wear ring. A smaller rotor makes rubbing less likely but can increase axial bypass. Of three proposals, B alone maintains a calculated gap of 30 µm or more and an estimated flow below 0.35 L/min across the tabulated dimensional cases. The worst gap is 33.59 µm. Its margin of 3.59 µm is smaller than the size of some form tolerances. Verify the assembled clearance directly before drawing any conclusion about feasibility.

free.step contains the three parts apart at the midpoints of their machining limits. fitted.step uses nominal elastic dimensions at 20 °C with a centred rotor. CAD solids share an interface without overlap. The separate offset case moves the rotor axis by 20 µm in the leakage model. profiles.dxf gives the front views and axial outlines of the free parts in mm. Use the PDF for limits, geometric controls and inspection notes. parts.csv lists the model components.

## Reproduce the calculation

Use Python 3.12 in a working copy of this directory. Keep assertions enabled.

    python -m pip install numpy scipy matplotlib pillow reportlab cadquery ezdxf
    python design.py
    python geometry.py
    python plots.py

The pressure comes from compatibility between two elastic cylinders under plane stress with free ends. Radii and boundary tractions are evaluated on the free geometry. The code adds uniform thermal expansion, with the ring and housing at 20 or 40 °C and the rotor at 20 or 60 °C. For B, cold nominal contact pressure is 15.6438 MPa. A radial finite element calculation uses linear elements and three point Gauss integration with independent unit pressure loads. mesh.csv compares interface pressure and the calculated concentric clearance with the closed form result.

The water pressure difference is 20 kPa. Static flow through the concentric annulus is evaluated with a high precision logarithmic expression. The separate eccentric model integrates a parallel slot approximation over the circumference. It assumes rigid circular surfaces with parallel axes. Water has a dynamic viscosity of 1.002 mPa·s at the cold setting and 0.653 mPa·s at the warm setting. Inlet effects, rotation, surface roughness, axial thermal growth, local form errors and change in shape due to the water pressure are omitted.

corners.csv contains 64 combinations of six size limits for each of three options and two thermal states. The warm column is 0 for the reference state and 1 for the warmer case. The housing and ring are assumed flush at the inlet. Effective overlap ranges from 29.95 to 30.05 mm. The greatest leakage and least gap come from different cases. fit.csv isolates interference at constant midpoint bore and rotor dimensions. The 121 steps move ring OD and housing ID symmetrically about their midpoint sizes.

section.zip holds two Tecplot zones of 51 radial points and 145 angles each. X and Y refer to fitted coordinates in mm. Elastic displacement is in micrometres and radial and hoop stresses in MPa. The hoop stress can jump at the interface. Radial traction is continuous. The field comes from the analytical cold solution.

## Rebuild the drawings and video

Start in code/ring in the downloaded package. After geometry.py, use Blender 4.3, FFmpeg with libx264 and DejaVu Sans.

    blender -b -t 4 -P ../assembly.py -- ring 0 80
    cd ..
    python drawings.py ring
    python industry_movies.py ring

Annotations document the current size limits. If the dimensions change, revise the annotations as well as the calculation. The video separates the fitted bodies for display. It does not simulate insertion.

Background references include [shaft and hub joints](https://mechanics.ju.se/MachineElements/shaft-hub.html), [KSB on internal leakage](https://www.ksb.com/en-global/centrifugal-pump-lexicon/article/internal-leakage-loss-1115928) and [ASME dimensioning and tolerancing](https://www.asme.org/codes-standards/find-codes-standards/y14-5-dimensioning-tolerancing).
