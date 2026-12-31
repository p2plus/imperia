#include "platform.h"
#import <Cocoa/Cocoa.h>
#include <algorithm>
#include <filesystem>
#include <sys/stat.h>
#include <unistd.h>
#define GLFW_INCLUDE_NONE
extern "C" const char* glfwGetKeyName(int key, int scancode);
namespace platform {
bool unzip(const std::string& f, const std::string& to, uintmax_t maxBytes, size_t maxFiles) { @autoreleasepool { NSTask* t = [NSTask new]; t.executableURL = [NSURL fileURLWithPath:@"/usr/bin/ditto"]; t.arguments = @[@"-x", @"-k", @"--norsrc", @"--noextattr", @"--noacl", [NSString stringWithUTF8String:f.c_str()], [NSString stringWithUTF8String:to.c_str()]]; if (![t launchAndReturnError:nil]) return false; 
    // Archivbomben: Umfang schon während des Entpackens messen, angegebene Größen können gelogen sein
    bool over = false; int blind = 0; auto check = [&] { std::error_code ec; uintmax_t sum = 0; size_t n = 0; for (std::filesystem::recursive_directory_iterator k(to, ec), end; !ec && k != end; k.increment(ec)) { struct stat st; if (!lstat(k->path().c_str(), &st)) sum += std::max(uintmax_t(st.st_size), uintmax_t(st.st_blocks) * 512); if (++n > maxFiles) return true; }
      blind = !ec ? 0 : ec == std::errc::no_such_file_or_directory ? blind + 1 : 1000; return sum > maxBytes || blind > 200; };   // nicht lesbar heißt abbrechen
    for (int i = 0; t.running && !over; i++) { usleep(10000); over = check() || i > 2000; } over = over || check();
    if (over) [t terminate]; [t waitUntilExit]; return !over && t.terminationStatus == 0; } }
void openFolder(const std::string& p) { [[NSWorkspace sharedWorkspace] openURL:[NSURL fileURLWithPath:[NSString stringWithUTF8String:p.c_str()]]]; }
bool german() { return [[[NSLocale preferredLanguages] firstObject] hasPrefix:@"de"]; }
bool displayAwake() { return CGMainDisplayID() != kCGNullDirectDisplay && !CGDisplayIsAsleep(CGMainDisplayID()); }
static Gesture g; static id mon;
void init() { if (mon) return; mon = [NSEvent addLocalMonitorForEventsMatchingMask:NSEventMaskMagnify | NSEventMaskRotate | NSEventMaskScrollWheel handler:^NSEvent*(NSEvent* e) {
    if (e.type == NSEventTypeMagnify) g.zoom += float(e.magnification); else if (e.type == NSEventTypeRotate) g.rotate += float(e.rotation);
    else if (e.hasPreciseScrollingDeltas) { g.panX += float(e.scrollingDeltaX); g.panY += float(e.scrollingDeltaY); } else g.wheel += float(e.scrollingDeltaY) > 0 ? 1.f : e.scrollingDeltaY < 0 ? -1.f : 0.f;
    return e; }]; }
Gesture take() { Gesture r = g; g = {}; return r; }
std::string resources() { return [[[NSBundle mainBundle] resourcePath] UTF8String]; }
std::string userDir() { if (const char* h = getenv("IMPERIA_HOME")) return h; NSString* p = [NSSearchPathForDirectoriesInDomains(NSApplicationSupportDirectory, NSUserDomainMask, YES) firstObject]; return std::string([p UTF8String]) + "/Imperia"; }
std::string keyName(int k) {
  switch (k) { case 32: return "Leer"; case 256: return "Esc"; case 257: return "Eingabe"; case 258: return "Tab"; case 259: return "Rück"; case 260: return "Einfg"; case 261: return "Entf"; case 266: return "Bild↑"; case 267: return "Bild↓"; case 268: return "Pos1"; case 269: return "Ende"; case 262: return "→"; case 263: return "←"; case 264: return "↓"; case 265: return "↑"; case 340: case 344: return "Umschalt"; case 341: case 345: return "Ctrl"; case 342: case 346: return "Option"; case 343: case 347: return "Befehl"; default: break; }
  if (k >= 290 && k <= 301) return "F" + std::to_string(k - 289); const char* n = glfwGetKeyName(k, 0); if (!n) return "?"; NSString* s = [[NSString stringWithUTF8String:n] uppercaseString]; return s ? [s UTF8String] : n; }
float refresh() { return float([NSScreen mainScreen].maximumFramesPerSecond); }
}
