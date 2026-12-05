// Runs the Khronos glTF-Validator on one file and prints {errors, warnings, messages} as JSON.
// Usage: NODE_PATH=<dir with node_modules> node validate.mjs <file.glb|file.gltf>
import { createRequire } from "node:module";
import { readFile } from "node:fs/promises";
import path from "node:path";

const require = createRequire(path.join(process.env.NODE_PATH || process.cwd(), "x.js"));
const validator = require("gltf-validator");
const file = process.argv[2];
const data = new Uint8Array(await readFile(file));
const report = await validator.validateBytes(data, {
  uri: path.basename(file),
  externalResourceFunction: (uri) =>
    readFile(path.resolve(path.dirname(file), decodeURIComponent(uri))).then((b) => new Uint8Array(b)),
});
const msgs = report.issues.messages.map((m) => ({ code: m.code, severity: m.severity, message: m.message, pointer: m.pointer }));
console.log(JSON.stringify({ errors: report.issues.numErrors, warnings: report.issues.numWarnings, messages: msgs.slice(0, 20) }));
