import Foundation
import CryptoKit

struct Header: Decodable {
    let repository: String
    let release: Int
}
struct Envelope: Encodable {
    let publicKey, payload, signature: Data
}

let payload = try Data(contentsOf: URL(fileURLWithPath: ".build/payload.json"))
let header = try JSONDecoder().decode(Header.self, from: payload)
guard header.release > 0, header.repository.range(of: #"\A[A-Za-z0-9_-]+/[A-Za-z0-9_-]+\z"#, options: .regularExpression) != nil else {
    fatalError("Use owner/repository and a positive release number.")
}
let folder = URL.applicationSupportDirectory.appending(path: "YAM Theme Publisher")
let fm = FileManager.default
try fm.createDirectory(at: folder, withIntermediateDirectories: true, attributes: [.posixPermissions: 0o700])
let name = SHA256.hash(data: Data(header.repository.utf8)).map { String(format: "%02x", $0) }.joined()
let url = folder.appending(path: name + ".key")
if !fm.fileExists(atPath: url.path) {
    let new = Curve25519.Signing.PrivateKey()
    umask(0o077)
    try new.rawRepresentation.write(to: url, options: .withoutOverwriting)
    print("New publisher key created. Back it up privately before publishing.")
}
let privateKey = try Curve25519.Signing.PrivateKey(rawRepresentation: Data(contentsOf: url))
let key = privateKey.publicKey.rawRepresentation
let package = Envelope(publicKey: key, payload: payload, signature: try privateKey.signature(for: payload))
let encoder = JSONEncoder()
encoder.outputFormatting = [.sortedKeys, .withoutEscapingSlashes]
try encoder.encode(package).write(to: URL(fileURLWithPath: "theme.yam"), options: .atomic)
print("Public key for \(header.repository) release \(header.release) · \(key.base64EncodedString())")
