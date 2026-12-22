# Exp-242 addendum · 23 July input

Written after the 6 August result and before 23 July was decoded.

The launcher refused the repackaged 23 July film in 0.22 s, before any decoding or inference. The camera wrote two of its last three packets with the same timestamp, so the file has 80,401 frames over 3,216.00 s and the intake rule allows no mismatch. The intake rule stays as it is.

Fix: a second lossless repackage that drops the last packet, leaving 80,400 frames over 3,216.00 s. Its video stream matches the first 80,400 packets of the camera file by MD5. Presence code, cutoff and pass rule are unchanged. The refusal does not count as the one run because nothing was decoded. The app would still refuse this file as the camera wrote it, which is a product limit worth fixing separately.
