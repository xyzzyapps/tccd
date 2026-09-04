#include <tcclib.h>
#ifdef _WIN32
void Sleep(unsigned int);
#define sleep_ms Sleep
#else
int usleep(unsigned int);
#define sleep_ms(x) usleep((x)*1000);
#endif

int fib(int n)
{
    return (n <= 2) ? 1 : fib(n-1) + fib(n-2);
}

int main(int argc, char** argv)
{
    sleep_ms(333);
    printf(" %d", fib(atoi(argv[1])));
    return 0;
}
