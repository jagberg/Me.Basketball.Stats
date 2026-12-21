import Foundation
import Vision
let keys: [VNHumanBodyPoseObservation.JointName] = [
    .nose, .leftShoulder, .rightShoulder, .leftElbow, .rightElbow,
    .leftWrist, .rightWrist, .leftHip, .rightHip, .leftAnkle, .rightAnkle
]
while let path = readLine() {
    try autoreleasepool {
        let request = VNDetectHumanBodyPoseRequest()
        try VNImageRequestHandler(url: URL(fileURLWithPath:path)).perform([request])
        let people = try (request.results ?? []).map { pose in
            try keys.map { key -> [Double] in
                let p = try pose.recognizedPoint(key)
                return [p.location.x, 1-p.location.y, Double(p.confidence)]
            }
        }
        print(String(decoding: try JSONEncoder().encode(people), as: UTF8.self))
        fflush(stdout)
    }
}
