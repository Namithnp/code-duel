#include <unistd.h>
#include <sys/syscall.h>

int main(){
	const char str[]="Hello World\n";
	syscall(SYS_write,1,str,sizeof str -1);
	// rax,fd-stdout(1),ptr to string,size
	return 0;
}
/*
check with strace ./a.out
write(1, "Hello World\n", 12Hello World
)
fd-file desceriptor
0 stdin
1 stdout
2 stderr
*/
