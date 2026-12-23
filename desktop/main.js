const { app, BrowserWindow, shell, Menu } = require("electron");
const http = require("http");
const fs = require("fs");
const path = require("path");

let mainWindow = null;
let server = null;
let serverPort = 0;

function getExeDir() {
  if (process.env.PORTABLE_EXECUTABLE_DIR) {
    return process.env.PORTABLE_EXECUTABLE_DIR;
  }
  return path.dirname(process.execPath);
}

function getWebRoot() {
  const packaged = path.join(process.resourcesPath, "web");
  if (fs.existsSync(packaged)) return packaged;
  return path.join(__dirname, "web");
}

function getMimeType(filePath) {
  const lower = filePath.toLowerCase();
  if (lower.endsWith(".html") || lower.endsWith(".htm")) return "text/html; charset=utf-8";
  if (lower.endsWith(".js") || lower.endsWith(".mjs")) return "application/javascript; charset=utf-8";
  if (lower.endsWith(".css")) return "text/css; charset=utf-8";
  if (lower.endsWith(".json")) return "application/json; charset=utf-8";
  if (lower.endsWith(".webmanifest")) return "application/manifest+json; charset=utf-8";
  if (lower.endsWith(".png")) return "image/png";
  if (lower.endsWith(".jpg") || lower.endsWith(".jpeg")) return "image/jpeg";
  if (lower.endsWith(".webp")) return "image/webp";
  if (lower.endsWith(".gif")) return "image/gif";
  if (lower.endsWith(".svg")) return "image/svg+xml";
  if (lower.endsWith(".ico")) return "image/x-icon";
  if (lower.endsWith(".woff2")) return "font/woff2";
  if (lower.endsWith(".woff")) return "font/woff";
  if (lower.endsWith(".ttf")) return "font/ttf";
  if (lower.endsWith(".mp3")) return "audio/mpeg";
  if (lower.endsWith(".mp4")) return "video/mp4";
  if (lower.endsWith(".pdf")) return "application/pdf";
  if (lower.endsWith(".am") || lower.endsWith(".txt") || /\.part\d+$/.test(lower)) return "text/plain; charset=utf-8";
  return "application/octet-stream";
}

function safeResolve(baseDir, reqPath) {
  const normalized = path.normalize(reqPath).replace(/^(\.\.(\/|\\|$))+/, "");
  const full = path.join(baseDir, normalized);
  if (!full.startsWith(path.resolve(baseDir))) return null;
  return full;
}

function startStaticServer() {
  const webRoot = path.resolve(getWebRoot());
  const exeDir = path.resolve(getExeDir());
  const externalPdfDir = path.join(exeDir, "PDF");
  const externalUnicodeDir = path.join(exeDir, "unicode_data");

  return new Promise((resolve, reject) => {
    const srv = http.createServer((req, res) => {
      if (req.method !== "GET" && req.method !== "HEAD") {
        res.writeHead(405);
        res.end();
        return;
      }
      const parsed = new URL(req.url || "/", "http://127.0.0.1");
      let urlPath = decodeURIComponent(parsed.pathname || "/");
      if (urlPath === "/") urlPath = "/index.html";

      let candidate = null;
      if (urlPath.startsWith("/PDF/") && fs.existsSync(externalPdfDir)) {
        candidate = safeResolve(externalPdfDir, urlPath.slice(5));
      } else if (urlPath.startsWith("/unicode_data/packs/") && fs.existsSync(path.join(externalUnicodeDir, "packs"))) {
        candidate = safeResolve(externalUnicodeDir, urlPath.slice("/unicode_data/".length));
      } else {
        candidate = safeResolve(webRoot, urlPath.replace(/^\/+/, ""));
      }

      if (!candidate || !fs.existsSync(candidate) || fs.statSync(candidate).isDirectory()) {
        res.writeHead(404, { "Content-Type": "text/plain; charset=utf-8" });
        res.end("Not found");
        return;
      }

      const stat = fs.statSync(candidate);
      res.writeHead(200, {
        "Content-Type": getMimeType(candidate),
        "Content-Length": stat.size,
        "Cache-Control": "no-cache"
      });
      if (req.method === "HEAD") {
        res.end();
        return;
      }
      fs.createReadStream(candidate).pipe(res);
    });

    srv.on("error", reject);
    srv.listen(0, "127.0.0.1", () => {
      const addr = srv.address();
      server = srv;
      serverPort = addr.port;
      resolve(addr.port);
    });
  });
}

function createWindow() {
  Menu.setApplicationMenu(null);
  const iconPath = path.join(getWebRoot(), "icon-512.png");
  mainWindow = new BrowserWindow({
    width: 1280,
    height: 800,
    fullscreen: true,
    autoHideMenuBar: true,
    backgroundColor: "#edf2ef",
    icon: fs.existsSync(iconPath) ? iconPath : undefined,
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true,
      sandbox: true
    }
  });

  const baseOrigin = `http://127.0.0.1:${serverPort}`;

  mainWindow.webContents.setWindowOpenHandler(({ url }) => {
    if (url.startsWith(baseOrigin)) {
      return { action: "allow" };
    }
    shell.openExternal(url);
    return { action: "deny" };
  });

  mainWindow.webContents.on("will-navigate", (event, url) => {
    if (!url.startsWith(baseOrigin) && !url.startsWith("blob:") && !url.startsWith("data:")) {
      event.preventDefault();
      shell.openExternal(url);
    }
  });

  mainWindow.loadURL(`${baseOrigin}/index.html`);

  mainWindow.webContents.on("before-input-event", (event, input) => {
    if (input.type === "keyDown" && input.key === "F11") {
      event.preventDefault();
      if (mainWindow) mainWindow.setFullScreen(!mainWindow.isFullScreen());
    }
  });

  mainWindow.on("closed", () => {
    mainWindow = null;
  });
}

app.whenReady().then(async () => {
  await startStaticServer();
  createWindow();
});

app.on("will-quit", () => {
  if (server) {
    try {
      server.close();
    } catch (e) {}
    server = null;
  }
});

app.on("window-all-closed", () => {
  if (process.platform !== "darwin") {
    app.quit();
  }
});
