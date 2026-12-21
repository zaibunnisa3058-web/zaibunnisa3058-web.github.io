# A wake forecast, frequency analysis and sparse sensing

[Forecast](https://zaibunnisa3058-web.github.io/projects/rom/) · [Spectral modes](https://zaibunnisa3058-web.github.io/projects/spod/) · [Sensors](https://zaibunnisa3058-web.github.io/projects/sensors/)

The question is whether a small set of coefficients can describe the velocity downstream of a cylinder at Re = 100. All three calculations use the same simulated flow. The examples were developed with AI assistance and contain no university data.

## Check the saved model

From a working copy of this folder run the following commands. Keep Python assertions enabled.

    python -m pip install numpy scipy matplotlib
    python replay.py

This advances the stored rank 8 operator through all 240 future frames and checks a velocity probe against trace_test.csv. The probe uses x = 0.80 m and y = 0.205 m. This checks the stored model, without recomputing the reference flow.

## Regenerate from the governing model

Use a C++17 compiler. The commands write results to the current folder, so run them in a fresh working copy. The large intermediate fields are regenerated locally.

    g++ -O3 -march=native -fopenmp-simd -std=c++17 record.cpp -o record
    ./record 30 0.04 18
    OPENBLAS_NUM_THREADS=2 python analyse.py
    python noise.py
    python figures.py

The [cylinder benchmark](https://zaibunnisa3058-web.github.io/projects/wake/) gives the geometry, boundary conditions, frequency check and mass imbalance. The solver here extends the run to 18 s. Starting at 6 s, every 125th lattice step is sampled. The last sample precedes 18 s. samples.bin is a native float64 array in C order with shape (720,41,101,2). The last dimension is u and v in m/s. Node centres range from 0.30 to 1.30 m along x and 0.005 to 0.405 m along y in 0.01 m increments. All 4,141 points have equal weight.

Training spans [6,14) s. All test fluctuations use the training mean. The POD basis is obtained from 480 columns. Projected DMD uses 479 consecutive pairs and its own basis from the first 479 columns. The forecast starts from the last training state, then advances without observations. The sensor estimate receives contemporaneous readings at each test frame. Relative errors are Frobenius norms of the difference divided by the norm of both test fluctuation components combined.

The Welch estimates use a periodic Hann window of 120 samples, a stride of 60, seven overlapping blocks and no further detrending. Each complex Fourier block is divided by the square root of the product of sample rate, squared window sum (sum of squared weights), number of blocks and number of points. Interior positive frequency bins receive a factor of √2. Summing the seven eigenvalues gives the one sided spectrum of the spatial mean of the squared fluctuations. The code verifies every bin with scipy.signal.welch and checks the integral against the weighted time signal.

## Reading the results

* errors.csv records training energy, projection, sensing and forecast errors for seven ranks. baselines.csv tests persistence and repetition of 20 frames.
* eigenvalues.csv gives the growth rate and frequency for each projected DMD eigenvalue. spectrum.csv gives normalized spectral densities in m²/s²/Hz.
* locations.csv records the chosen components in selection order. noise.csv compares exact variance propagation with 500 draws per noise scale, seed 237.
* wake_modes.zip contains four Tecplot zones. X and Y are metres. V fields are fluctuations in m/s. Measured marks selected locations. SPOD fields are the real and imaginary transverse parts of unit norm complex modes. The same modes apply to every zone.
* model.npz holds the basis W, reduced map G, last training fluctuation, training mean, POD basis r and selected indices piv. plots.npz is an intermediate file for graphics. Modal signs may reverse without changing the physics.

Rank 8 gives a 4.72% forecast error. The 3.36% projection error uses complete test fields and the 5.08% sensing error uses exact simulated readings. All results are specific to this periodic operating condition. Reader scripts and graph data accompany the [forecast study](https://zaibunnisa3058-web.github.io/projects/rom/).

Methods follow [Tu and colleagues](https://doi.org/10.3934/jcd.2014.1.391), [Towne, Schmidt and Colonius](https://doi.org/10.1017/jfm.2018.283) and [Manohar and colleagues](https://arxiv.org/abs/1701.07569).
