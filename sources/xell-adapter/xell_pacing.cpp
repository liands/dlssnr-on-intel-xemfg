// SPDX-License-Identifier: GPL-3.0-or-later
// Process-local XeLL API adapter. Intel's binary is forwarded without modification.
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <cstdint>
#include <cstdio>
#include <cwchar>

struct SleepParams { std::uint32_t minimumIntervalUs; std::uint32_t flags; };
static_assert(sizeof(SleepParams) == 8);
using SetSleepModeFn = int (__cdecl*)(void*, const SleepParams*);
static HMODULE selfModule;
static INIT_ONCE init = INIT_ONCE_STATIC_INIT;
static SetSleepModeFn original;
static unsigned mode;
static wchar_t tracePath[32768];
static SRWLOCK traceLock = SRWLOCK_INIT;

static BOOL CALLBACK Initialize(PINIT_ONCE, PVOID, PVOID*) {
    wchar_t path[32768];
    const DWORD length = GetModuleFileNameW(selfModule, path, 32768);
    if (!length || length >= 32768) return FALSE;
    wchar_t* slash = wcsrchr(path, L'\\');
    if (!slash) return FALSE;
    slash[1] = 0;
    wchar_t vendorPath[32768];
    if (swprintf_s(vendorPath, L"%slibxell_intel.dll", path) < 0) return FALSE;
    const HMODULE vendor = LoadLibraryExW(vendorPath, nullptr,
        LOAD_LIBRARY_SEARCH_DLL_LOAD_DIR | LOAD_LIBRARY_SEARCH_SYSTEM32);
    if (!vendor) return FALSE;
    original = reinterpret_cast<SetSleepModeFn>(GetProcAddress(vendor, "xellSetSleepMode"));
    if (!original) return FALSE;
    wchar_t value[32]{};
    GetEnvironmentVariableW(L"NR_MAGPIE_PACING", value, 32);
    if (wcscmp(value, L"unlimited") == 0) mode = 2;
    else if (wcscmp(value, L"custom") == 0) mode = 1;
    // The adapter lives in <application>/magpie. Never log to a global directory.
    slash[0] = 0;
    slash = wcsrchr(path, L'\\');
    if (slash) {
        slash[1] = 0;
        swprintf_s(tracePath, L"%smagpie-bridge\\work\\xell-pacing.jsonl", path);
    }
    return TRUE;
}

extern "C" __declspec(dllexport) int __cdecl xellSetSleepMode(void* context, const SleepParams* params) {
    if (!InitOnceExecuteOnce(&init, Initialize, nullptr, nullptr) || !original) return -1000;
    SleepParams adjusted{};
    const SleepParams* applied = params;
    if (params) {
        adjusted = *params;
        // A public API value of zero removes only the FPS cap. All latency/boost/reserved bits survive.
        // Idle/low-latency-disabled requests retain their original semantics as well.
        if (mode == 2 && (adjusted.flags & 1u)) adjusted.minimumIntervalUs = 0;
        applied = &adjusted;
    }
    const int result = original(context, applied);
    if (tracePath[0]) {
        char line[240];
        const int length = sprintf_s(line,
            "{\"pid\":%lu,\"mode\":%u,\"requested_us\":%u,\"applied_us\":%u,\"flags\":%u,\"null_params\":%s,\"result\":%d}\n",
            GetCurrentProcessId(), mode, params ? params->minimumIntervalUs : 0,
            applied ? applied->minimumIntervalUs : 0, applied ? applied->flags : 0,
            params ? "false" : "true", result);
        if (length > 0) {
            AcquireSRWLockExclusive(&traceLock);
            HANDLE file = CreateFileW(tracePath, FILE_APPEND_DATA, FILE_SHARE_READ | FILE_SHARE_WRITE,
                nullptr, OPEN_ALWAYS, FILE_ATTRIBUTE_NORMAL, nullptr);
            if (file != INVALID_HANDLE_VALUE) {
                DWORD written;
                WriteFile(file, line, static_cast<DWORD>(length), &written, nullptr);
                CloseHandle(file);
            }
            ReleaseSRWLockExclusive(&traceLock);
        }
    }
    return result;
}

// Diagnostic capability of this adapter, independent of Intel's SDK version API.
extern "C" __declspec(dllexport) unsigned __cdecl nrXeLLPacingAdapterVersion() { return 1; }

BOOL WINAPI DllMain(HINSTANCE module, DWORD reason, LPVOID) {
    if (reason == DLL_PROCESS_ATTACH) { selfModule = module; DisableThreadLibraryCalls(module); }
    return TRUE;
}
