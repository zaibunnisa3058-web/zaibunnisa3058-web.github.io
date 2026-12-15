# Zaib Un Nisa, PhD

I’m an applied mathematician based in Edmonton, Canada. My work connects mathematical analysis, computer simulation and university teaching.

This repository contains my research portfolio and the calculations behind two independent cooling studies. The site includes nine project descriptions, selected publications, the mathematics courses I have taught and my [CV](Zaib_Un_Nisa_CV.pdf).

[GitHub profile](https://github.com/zaibunnisa3058-web) · [Research profile](https://orcid.org/0000-0002-3564-7221)

## How much does a small change in channel height matter?

In the cold plate model, water flows through six channels in parallel. When one channel becomes 0.10 mm shallower, its share of the flow drops by 20.7% even though the total flow stays fixed at 0.5 L/min. The interactive study lets you change the channel height and compare the six flow rates.

The second calculation estimates how much the coolant warms as it carries away 120 W. Both examples use simplified models. The [assumptions](code/README.txt) explain what they include and what still needs testing.

## Reproduce the calculations

Run the following commands in the repository folder with Python 3 installed. The script writes the results to the current folder.

```sh
python -m pip install numpy
python code/cooling_network.py
```

Compare the output with the [101 calculated cases](code/cooling_results.csv). The [Python model](code/cooling_network.py) and [browser model](model.js) use the same rectangular duct conductance equation.

## Explore the site

Open [index.html](index.html) in a browser. The site uses plain HTML, CSS and JavaScript. All project diagrams and typefaces are included. The font licences are available for [DM Sans](assets/dm-sans-license.txt) and [DM Mono](assets/dm-mono-license.txt).
