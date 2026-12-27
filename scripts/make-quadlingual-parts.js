const fs = require("fs");
const path = require("path");

const APP = "C:/phpserver/www/MaktabaJibreelAllBooksSearch";
const CORPUS = "C:/phpserver/www/urdu-english-fiqh-corpus/quadlingual_corpora";
const TARGET = 41943040;

const smallFiles = [
  "aqaid", "arabi", "Aslah", "dNizami", "deoband", "dua", "funoon",
  "jtr", "khatmeNabuwat", "lughat", "quran", "rasail", "seerat", "tareekh", "zuban"
];
const splitFiles = ["dataRef", "All", "data"];

function countNewlines(buf) {
  let n = 0;
  for (let i = 0; i < buf.length; i++) if (buf[i] === 0x0a) n++;
  return n;
}

function splitFile(srcName, baseName) {
  const src = path.join(CORPUS, srcName);
  const buf = fs.readFileSync(src);
  const total = buf.length;
  const parts = [];
  let start = 0;
  while (start < total) {
    let end = Math.min(start + TARGET, total);
    if (end < total) {
      let cut = -1;
      for (let i = end; i > start + 1024 * 1024; i--) {
        if (buf[i - 1] === 0x0a) { cut = i; break; }
      }
      if (cut === -1) throw new Error("No newline found near boundary in " + srcName);
      end = cut;
    }
    parts.push({ start, end });
    start = end;
  }
  const oldParts = fs.readdirSync(APP).filter(f => new RegExp("^" + baseName.replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + "\\.part\\d+$", "i").test(f));
  for (const old of oldParts) fs.unlinkSync(path.join(APP, old));
  const sizes = [];
  parts.forEach((p, idx) => {
    const name = baseName + ".part" + (idx + 1);
    fs.writeFileSync(path.join(APP, name), buf.slice(p.start, p.end));
    sizes.push({ part: idx + 1, size: p.end - p.start, startsWithBom: idx === 0 && buf[p.start] === 0xef && buf[p.start + 1] === 0xbb });
  });
  const full = path.join(APP, baseName + ".AM");
  if (fs.existsSync(full)) fs.unlinkSync(full);
  const recombined = parts.reduce((acc, p) => acc + (p.end - p.start), 0);
  if (recombined !== total) throw new Error("Split size mismatch for " + baseName);
  console.log(baseName + ": " + total + " bytes -> " + parts.length + " parts, lines=" + countNewlines(buf));
  sizes.forEach(s => console.log("   part" + s.part + ": " + s.size + (s.startsWithBom ? " (BOM)" : "")));
  return sizes;
}

for (const name of smallFiles) {
  const src = path.join(CORPUS, name + "_quadlingual.AM");
  const dest = path.join(APP, name + ".AM");
  const buf = fs.readFileSync(src);
  fs.writeFileSync(dest, buf);
  console.log(name + ".AM: replaced, " + buf.length + " bytes, lines=" + countNewlines(buf) + (buf[0] === 0xef ? " (BOM)" : ""));
}

const report = {};
report.dataRef = splitFile("dataRef_quadlingual.AM", "dataRef.AM");
report.All = splitFile("All_quadlingual.AM", "All.AM");
report.data = splitFile("data_quadlingual.AM", "data.AM");
fs.writeFileSync(path.join(APP, "scripts", "quad-parts-report.json"), JSON.stringify(report, null, 2));
console.log("DONE");
