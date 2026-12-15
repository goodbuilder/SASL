# Image-loss sensitivity contract

## Purpose

Compare the frozen component-wise Huber image objective with ordinary squared
image residuals under otherwise identical stereo-calibration inputs. This is an
offline sensitivity analysis; it does not claim that either loss is universally
preferable.

## Method and inputs

`calibration_solver.solve_calibration(..., image_loss="huber")` is the default
and preserves the existing method. Use `image_loss="squared"` for the
comparison. Huber uses standardized scalar image residuals with scale 1.345;
the squared option uses `rho(z) = z` for those residuals. In both cases, B's
drone-RTK prior and the RPY_IMU roll/pitch priors remain quadratic Gaussian
terms. The inner latent-point fit uses matching image weights: Huber
IRLS weights for Huber, unit weights for squared loss. Invalid selectors fail
before optimization.

Hold fixed the image-pair IDs and UV observations, camera optical-center
observations and covariance, drone-RTK observations and covariance when used,
initial yaw, attitude variant, intrinsics, pixel sigma, solver version and all
other configuration. Run Huber and squared loss as paired cases from the same
stored inputs; do not regenerate sensor noise between the pair. The selector
is an estimator option and must not receive simulator truth.

## Coordinate and output contract

- Camera centers, drone-RTK positions, reconstructed latent points and their
  covariance are in world ENU order `[east, north, up]`, metres and square
  metres respectively.
- Image observations are left/right optical RDF projections expressed as
  `[u, v]` pixel coordinates. Image residuals are scalar pixel components
  standardized by the configured pixel sigma.
- Attitude parameters and their covariance use the solver's declared optical
  roll, pitch-correction and heading order in radians and radians squared.
- Results retain the existing convergence, rank, estimated-attitude and
  evaluation contracts, and record the selected loss in `optimizer_policy`.

## Pass/fail criteria

- The default selector and explicit `image_loss="huber"` must return identical
  solver payloads for identical inputs.
- Squared loss must return `rho(z)=z` and unit inner image weights at every
  residual magnitude; sensor-prior blocks remain quadratic.
- Invalid loss names fail explicitly.
- A paired sensitivity result is reportable only when both cases use identical
  input hashes, selected pair IDs, solver settings and evaluation population.
  Report convergence/rank, finite position RMSE and reconstruction validity
  for both cases, retaining failures and heavy tails. Do not treat numerical
  convergence as accuracy or Monte Carlo draws as independent flights.

This selector does not change the recorded RTK interpolation covariance policy
or model temporal covariance between interpolated samples. A corrected
covariance experiment is a separate factor and must not be mixed into this
loss-only comparison.
