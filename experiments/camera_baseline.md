# Experiment 001 - Camera Baseline

## Date
December 9, 2026

## Objective
Evaluate camera capture performance and hand
visibility under vertical and horizontal
projection configurations.

## Equipment
- UGREEN Finecam Lite 4K
- Projector
- Lenovo IdeaPad Flex 5

## Camera Configuration
- Requested resolution: 1280 x 720
- Requested frame rate: 30 FPS
- Backend: DirectShow
- Compression: MJPEG
- Camera mounted on top of projector

## Results

| Metric | Wall | Table |
|--------|------|-------|
| Measured FPS | 29.0 | 20.1 |
| Hand visibility | Clear | Clear |
| Frame interval (ms) | 34.48 | 49.75 |

## Findings
The wall configuration achieved a frame rate
close to the requested 30 FPS.

The tabletop configuration achieved 20.1 FPS,
representing a 30.7% reduction compared to
the wall configuration.

Hand visibility remained clear in both setups.

## Potential Causes
- Automatic exposure
- Lighting conditions
- Surface reflectivity
- Processing workload

These causes have not yet been confirmed.

## Limitations
- Single preliminary measurement per configuration
- Actual negotiated resolution not recorded
- Lighting conditions not quantified
- No hand landmark inference performed
- No end-to-end interaction latency measured

## Conclusion
Both configurations demonstrated functional
camera capture. Further experiments are required
to investigate tabletop frame rate reduction
and its effect on fingertip tracking.
