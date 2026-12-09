#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <string.h>
#include <sys/wait.h>

int main(){
	char line[256];
	while(1){
		// using unicode \x1b[31m text \x1b[0m for color effetcs,31 for red 
		printf("\x1b[31mtsh>\x1b[0m ");
		if(!fgets(line,sizeof(line),stdin)) break; // ctrl+d for quiitting the shell
		// adding basic fn
		// split "ls -l" into {"ls","-l","/tmp",NULL};
		char *args[21];
		int n=0;
		char *w;
		for(w=strtok(line," \n");w && n<20;w=strtok(NULL," \n")){
			args[n++]=w;
		}
		args[n]=NULL;
		if(n==0) continue;
		if(strcmp(args[0],"exit")==0) break;
		// call fork process for making child process
		pid_t pid=fork();
		if(pid==0){
		execvp(args[0],args); // run my own code in the child process
		printf("not found: %s\n",args[0]);
		exit(1);
		}
		waitpid(pid,NULL,0); // waiting till child process finishes
	}
	return 0;
}
