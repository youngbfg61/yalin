// Windows desteğini denemek için küçük program: bir ileti kutusu gösterir.
#include <windows.h>
int WINAPI WinMain(HINSTANCE a, HINSTANCE b, LPSTR c, int d) {
    MessageBoxA(0, sizeof(void *) == 8 ? "64 bit Windows programi calisiyor" : "32 bit Windows programi calisiyor", "Deneme", MB_OK);
    return 0;
}
