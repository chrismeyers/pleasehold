'''A utility module that helps with terminal manipulation'''

import os
import sys

STD_OUTPUT_HANDLE = -11
ENABLE_VIRTUAL_TERMINAL_PROCESSING = 0x0004


def enable_virtual_terminal():
    '''Enables ANSI escape sequence processing on Windows consoles'''
    if os.name != 'nt':
        return

    import ctypes
    from ctypes import wintypes

    kernel32 = ctypes.WinDLL('kernel32', use_last_error=True)
    kernel32.GetStdHandle.argtypes = [wintypes.DWORD]
    kernel32.GetStdHandle.restype = wintypes.HANDLE
    kernel32.GetConsoleMode.argtypes = [wintypes.HANDLE, wintypes.LPDWORD]
    kernel32.GetConsoleMode.restype = wintypes.BOOL
    kernel32.SetConsoleMode.argtypes = [wintypes.HANDLE, wintypes.DWORD]
    kernel32.SetConsoleMode.restype = wintypes.BOOL

    handle = kernel32.GetStdHandle(STD_OUTPUT_HANDLE)
    if handle is None or handle == wintypes.HANDLE(-1).value:
        return

    mode = wintypes.DWORD()
    if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
        if not (mode.value & ENABLE_VIRTUAL_TERMINAL_PROCESSING):
            kernel32.SetConsoleMode(
                handle, mode.value | ENABLE_VIRTUAL_TERMINAL_PROCESSING)


enable_virtual_terminal()


def clear_line():
    '''Clears all the text on the current line'''
    sys.stdout.write('\x1b[2K\r')


def move_line_up():
    '''Moves the terminal cursor up one line'''
    sys.stdout.write('\033[F')


def move_line_down():
    '''Moves the terminal cursor down one line'''
    sys.stdout.write('\n')
