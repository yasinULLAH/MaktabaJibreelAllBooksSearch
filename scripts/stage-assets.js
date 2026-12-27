const fs = require("fs");
const path = require("path");

const root = path.resolve(__dirname, "..");
const target = process.argv[2] ? path.resolve(process.argv[2]) : null;
if (!target) {
  console.error("Usage: node scripts/stage-assets.js <dest>");
  process.exit(1);
}

const coreFiles = [
  "index.html",
  "help.html",
  "vid.html",
  "sw.js",
  "manifest.json",
  "manifest.webmanifest",
  "jquery.min.js",
  "localforage.js",
  "eng_ur_db.js",
  "fatawa.js",
  "fatawa_eng.js",
  "icon.png",
  "icon-192.png",
  "icon-512.png",
  "drive_pages_map.js"
];

const rootEntries = fs.readdirSync(root);
const amFiles = rootEntries.filter((name) => {
  if (name === "All.AM" || name === "dataRef.AM" || name === "data.AM") return false;
  if (/\.AM$/i.test(name)) return true;
  if (/^(dataRef|All|data)\.AM\.part\d+$/i.test(name)) return true;
  return false;
});

const unicodeMetaFiles = [
  path.join("unicode_data", "catalog.js"),
  path.join("unicode_data", "library.js")
];

fs.rmSync(target, { recursive: true, force: true });
fs.mkdirSync(target, { recursive: true });

let totalBytes = 0;
let copiedCount = 0;

function copyRel(rel) {
  const src = path.join(root, rel);
  if (!fs.existsSync(src)) {
    throw new Error("Missing required asset: " + rel);
  }
  const dest = path.join(target, rel);
  fs.mkdirSync(path.dirname(dest), { recursive: true });
  fs.copyFileSync(src, dest);
  const st = fs.statSync(dest);
  totalBytes += st.size;
  copiedCount++;
}

for (const f of coreFiles) {
  copyRel(f);
}
for (const f of amFiles.sort()) {
  copyRel(f);
}
for (const f of unicodeMetaFiles) {
  if (fs.existsSync(path.join(root, f))) {
    copyRel(f);
  }
}

for (const req of ["index.html", "dataRef.AM.part1", "dataRef.AM.part2", "dataRef.AM.part3", "dataRef.AM.part4", "dataRef.AM.part5", "dataRef.AM.part6", "dataRef.AM.part7", "dataRef.AM.part8", "dataRef.AM.part9", "dataRef.AM.part10"]) {
  if (!fs.existsSync(path.join(target, req))) {
    throw new Error("Validation failed, missing: " + req);
  }
}

console.log(`Staged ${copiedCount} files (${(totalBytes / (1024 * 1024)).toFixed(2)} MB) into ${target}`);
