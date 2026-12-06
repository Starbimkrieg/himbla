// A test browser never captures the mouse. The game asks for pointer lock when play starts (src/input.js lock); a
// headless Chromium on Windows is suspected of clamping the desktop's cursor to the screen's middle while a tool runs.
// Call on a page before it loads the game: requestPointerLock does nothing, so the game stays in play, unlocked.
export const noPointerLock = (page) => page.addInitScript(() => {
  Element.prototype.requestPointerLock = function () { return Promise.resolve(); };
});
