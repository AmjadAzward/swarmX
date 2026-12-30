import Foundation
import FoundationModels

struct Input: Decodable {
    let system: String
    let data: String
    let maxTokens: Int
    let temperature: Double?
}

guard SystemLanguageModel.default.isAvailable else { exit(2) }
if CommandLine.arguments.contains("--check") {
    print("system-default")
    exit(0)
}
let input = try JSONDecoder().decode(Input.self, from: FileHandle.standardInput.readDataToEndOfFile())
let session = LanguageModelSession(instructions: input.system)
let options = GenerationOptions(temperature: input.temperature, maximumResponseTokens: input.maxTokens)
let response = try await session.respond(to: input.data, options: options)
print(response.content)
