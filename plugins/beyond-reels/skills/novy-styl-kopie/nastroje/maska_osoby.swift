// Maska osoby z Apple Vision (VNGeneratePersonSegmentationRequest, kvalita accurate)
// použití: swiftc -O maska_osoby.swift -o maska_osoby && ./maska_osoby vstup.png maska.png
import Foundation
import Vision
import CoreImage
import ImageIO
import UniformTypeIdentifiers

let a = CommandLine.arguments
guard a.count == 3, let src = CGImageSourceCreateWithURL(URL(fileURLWithPath: a[1]) as CFURL, nil),
      let img = CGImageSourceCreateImageAtIndex(src, 0, nil) else { print("použití: maska_osoby vstup.png maska.png"); exit(1) }
let req = VNGeneratePersonSegmentationRequest()
req.qualityLevel = .accurate
req.outputPixelFormat = kCVPixelFormatType_OneComponent8
try VNImageRequestHandler(cgImage: img, options: [:]).perform([req])
guard let buf = req.results?.first?.pixelBuffer else { print("osoba nenalezena"); exit(2) }
let ci = CIImage(cvPixelBuffer: buf)
let ctx = CIContext()
guard let out = ctx.createCGImage(ci, from: ci.extent),
      let dst = CGImageDestinationCreateWithURL(URL(fileURLWithPath: a[2]) as CFURL, UTType.png.identifier as CFString, 1, nil) else { exit(3) }
CGImageDestinationAddImage(dst, out, nil)
CGImageDestinationFinalize(dst)
