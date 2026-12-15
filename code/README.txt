INDEPENDENT COOLING STUDIES
Prepared for Zaib Un Nisa's portfolio with AI assistance.

Run with Python 3 and NumPy.
python cooling_network.py

The script writes the channel height sweep to cooling_results.csv.

HEIGHT STUDY
Six parallel channels, 80 mm long, width 2 mm, nominal height 1 mm.
Channel 4 height decreases by 0 to 100 micrometres.
Fixed total water flow 0.5 L/min. Dynamic viscosity 0.00089 Pa.s.
All branches share the same pressure difference.

ENERGY STUDY
Six channels, 180 mm long, width 4 mm, height 3 mm.
Heat load 120 W, density 997 kg/m3, specific heat 4180 J/kg.K.
The energy balance predicts mixed bulk coolant rise.

Both studies use fully developed laminar rectangular duct resistance,
evaluated with 200 odd Fourier terms. Entrance and manifold losses,
wall temperatures, contact resistance and experimental validation
are outside the calculation. These studies are preliminary.
