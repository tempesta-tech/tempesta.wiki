To create QTCreator IDE project for the repo, to be able to navigate the code easier, do the following:

Download [file](https://github.com/tempesta-tech/tempesta/wiki/tempesta.tar) to the tempesta root folder

`tar xvf tempesta.tar`

`git ls-files "*.c" "*.h" "*.S" > tempesta.files`

Correct the path to linux kernel in `tempesta.includes` file

Launch `tempesta.creator` or open it as a project, if you don't have the file association set.
