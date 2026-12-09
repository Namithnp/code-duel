# <shell in c>
**Question:** : Tweaking around with system calls and go deep on kernel level  

**What I tried:** Built `tsh`, a minimal shell: read a line → split into words → `fork` → `execvp` → `waitpid`.  

**What happened:** mimicking the zsh,bash terminal tried doing one shell of my own

**Surprises / wrong guesses:** Got what i expected,it was fun

**Takeaway:** shell is just loop with fork,exec,wait

**How to run:**
    gcc -Wall tsh.c -o tsh
    ./tsh
/*fn u can try: ls,ls -l,exit,echo,etc*/
/* cd wont work as its in child process*/

**Help used:** - 
Making your own Linux Shell in C: https://www.geeksforgeeks.org/making-linux-shell-c/
- fork() in C: https://www.geeksforgeeks.org/fork-system-call/
- exec family of functions in C: https://www.geeksforgeeks.org/exec-family-of-functions-in-c/
- Wait system call in C: https://www.geeksforgeeks.org/wait-system-call-c/
- Difference between fork() and exec(): https://www.geeksforgeeks.org/difference-fork-exec/

**Short notes**
//Setup// sudo dnf install build-essential manpages-dev strace gdb linux-headers-$(uname -r)
man 2 --- /for syscalls like fork,execv
man 3 --- /for libc fn like printf
strace ./a.out /gives all sys call fn used by the prog
strace ls

headers for syscall unistd.h, sys/syscall.h
syntax
syscall(SYS_write/SYS_getid,.....) // max 6 args follows x86_64 linux args register conv arch check google 
// these pass directly through registers
fixed registers
rax rdi rsi rdx r10 r9
rdx-data
rsi-source index
syscall error -1 - errno

### Shell basics
- `fork()` : copies the process. Returns 0 in the child, the child's PID in the parent.
- `execvp(args[0], args)` : the child becomes the command. `args` must end with NULL. Only returns if it failed.
  (`execve` is the real syscall; execv/execvp/execl are libc wrappers.)
- `waitpid(pid, &status, 0)` : the parent waits for the child. `WEXITSTATUS(status)` = exit code.
- In the child after a failed exec, use `_exit()`, not `exit()`.
- `cd` must be a built-in (`chdir()` in the shell itself), because each process has its own current directory.
