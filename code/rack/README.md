# DC01 • Machined cold plate for a server cooling loop

[Study and video](https://zaibunnisa3058-web.github.io/projects/rack/) · [A3 drawings](drawing.pdf) · [STEP assembly](assembly.step) · [DXF profiles](profiles.dxf)

This design study asks how tightly the six channels of a server cold plate need to be machined. The targets are assumed and the inspection readings are simulated. The drawings are for design review. No prototype was built or tested for this example.

## Design decision

The 180 × 100 × 12 mm assembly follows the existing 120 W thermal example. The cover is 3 mm thick. The base is 9 mm thick and has six channels. The slots are dimensioned from a common edge. Eight holes are drilled through the joined pair.

The proposed flow floor is 95 mL/min per passage at 600 mL/min total. Revision B uses a width of 4.00 ±0.03 mm and a depth of 3.00 ±0.02 mm. At equal available pressure, the weakest passage receives 95.40 mL/min. A deficit of about 0.27 Pa at that channel uses up the margin. Measure distribution at the headers before freezing the machining limits.

## Open the engineering files

The A3 sheets show position relative to A, B and C, flatness of the contact face and parallelism of the upper face. Use the explicit limits in the drawing. The STEP file contains two solids in face contact. The six water passages are voids. The geometry is nominal at 20 °C. No allowances for joining distortion, bond layer or cutters are included.

The DXF contains two plan views in mm. The base starts at (0,0) and the lid at (200,0). The GROOVES layer shows pockets, not through cuts. HOLES is a through pattern. The DXF conveys profiles only. Use the drawings for depths, dimensional limits and geometric controls. parts.csv is the parts list.

## Reproduce

In a copy of the rack directory run these commands. Use Python 3.12. The calculation needs NumPy. Geometry needs CadQuery and ezdxf.

    python -m pip install numpy scipy matplotlib pillow reportlab cadquery ezdxf
    python design.py
    python geometry.py
    python plots.py

design.py tests 4,096 section combinations for each tolerance specification. Every channel can independently have its low or high width and depth. Their length is common. The maximum pressure case and the minimum branch case occur at different combinations. The pressure in comparison.csv is evaluated at 180 mm. The script also checks 180.10 mm for the highest passage loss. Each result is based on fully developed rectangular laminar flow. The simplified temperature estimate assigns 20 W to each passage. See [the separate thermal field](https://zaibunnisa3058-web.github.io/projects/thermal/) for conduction.

The DXF and STEP files are regenerated and reopened by geometry.py. The two volumes, eight hole locations per body, six slot floors, bounding dimensions and overlap are checked. inspection.csv contains a constructed example of straight, parallel axes. A coordinate measurement of actual parts requires the complete datum setup and measured surfaces.

The Tecplot archive allocation.zip contains 61 × 61 points. X and Y are width and depth half tolerances in micrometres, not spatial coordinates. The other columns are share in percent, friction loss in Pa and bulk rise in K. header.csv is a separate supply pressure sensitivity calculation. stations.csv gives the mixed temperature profile assuming uniform heat input per length.

## Rebuild the drawings and video

In the downloaded package start in code/rack after running geometry.py. Blender 4.3, FFmpeg with libx264 and DejaVu Sans are needed for rendering.

    blender -b -t 4 -P ../assembly.py -- rack 0 80
    cd ..
    python drawings.py rack
    python industry_movies.py rack

The drawing script documents the issued design dimensions. If a design input is edited, review and revise its annotations, calculations and limits together. The animation shows an exploded view followed by static flow cases. The CAD separation is for visibility.

References include [ASME dimensioning and tolerancing](https://www.asme.org/codes-standards/find-codes-standards/y14-5-dimensioning-tolerancing) and [position with basic dimensions](https://www.gdandtbasics.com/position-tolerance-and-basic-dimensions/). The targets belong to this example.
