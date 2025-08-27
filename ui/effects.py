import sys
import ctypes
from ctypes import wintypes

def apply_glass_effect(window_handle, theme='light'):
    """
    Applies a glass/acrylic effect to the window background.
    NOTE: This is a Windows-only feature (Windows 10/11).
    """
    if sys.platform != "win32":
        print("Glass effect is only supported on Windows.")
        return

    try:
        user32 = ctypes.windll.user32
        
        class ACCENTPOLICY(ctypes.Structure):
            _fields_ = [
                ("AccentState", ctypes.c_uint),
                ("AccentFlags", ctypes.c_uint),
                ("GradientColor", ctypes.c_uint),
                ("AnimationId", ctypes.c_uint)
            ]

        class WINDOWCOMPOSITIONATTRIBDATA(ctypes.Structure):
            _fields_ = [
                ("Attribute", ctypes.c_int),
                ("Data", ctypes.POINTER(ACCENTPOLICY)),
                ("SizeOfData", ctypes.c_size_t)
            ]

        # Use ACCENT_ENABLE_ACRYLICBLURBEHIND for a modern blur effect
        accent = ACCENTPOLICY()
        accent.AccentState = 4 
        
        # Set a subtle gradient color (transparency is key)
        # Format is AABBGGRR in hex
        if theme == 'dark':
            gradient_color = 0x99202020 # Semi-transparent dark gray
        else:
            gradient_color = 0x99FFFFFF # Semi-transparent white
        
        accent.GradientColor = gradient_color

        data = WINDOWCOMPOSITIONATTRIBDATA()
        data.Attribute = 19 # WCA_ACCENT_POLICY
        data.SizeOfData = ctypes.sizeof(accent)
        data.Data = ctypes.pointer(accent)

        user32.SetWindowCompositionAttribute(int(window_handle), ctypes.pointer(data))

    except Exception as e:
        print(f"Failed to apply glass effect: {e}")

def remove_glass_effect(window_handle):
    """Removes the glass effect from the window by setting a default policy."""
    if sys.platform != "win32":
        return
        
    try:
        user32 = ctypes.windll.user32
        
        class ACCENTPOLICY(ctypes.Structure):
            _fields_ = [("AccentState", ctypes.c_uint), ("AccentFlags", ctypes.c_uint), ("GradientColor", ctypes.c_uint), ("AnimationId", ctypes.c_uint)]
        class WINDOWCOMPOSITIONATTRIBDATA(ctypes.Structure):
            _fields_ = [("Attribute", ctypes.c_int), ("Data", ctypes.POINTER(ACCENTPOLICY)), ("SizeOfData", ctypes.c_size_t)]

        accent = ACCENTPOLICY()
        accent.AccentState = 0 # ACCENT_DISABLED

        data = WINDOWCOMPOSITIONATTRIBDATA()
        data.Attribute = 19 # WCA_ACCENT_POLICY
        data.SizeOfData = ctypes.sizeof(accent)
        data.Data = ctypes.pointer(accent)
        
        user32.SetWindowCompositionAttribute(int(window_handle), ctypes.pointer(data))
    except Exception as e:
        print(f"Failed to remove glass effect: {e}")
