# Turbo (Programming Language)
(Title Not Finalized)

Turbo is a new programming language for swift and easy prototyping.
Turbo enables developers to move fast while building reliable and stable code.

### Clang Features
- Lightning Fast Compile Time
- Robust and Expressive Types
- Super Speed Runtime

See the reference guide for more information:
https://achoidev.github.io/langTest/


## Progress
Turbo is currently in the earliest phases of its development.
We have no official release of our compiler at this time.
Please check the repo's issues section for more information on the current state of the project.

## Setup Instructions
You will need to install our forked version of qbepy. The pip command below will do this:

```bash
pip install -e qbepy-fork
```

The command must be re-ran whenever changes are made to qbepy. It is recommended that you create a Python virtual environment to avoid installing qbepy-fork globally. If you do so, please name your venv "py-venv". It is listed on the .gitignore to avoid commiting the virtual environment.

Please also have clang available on your path. It is necessary for the assembler and linking stage.

## Project Management Status (Dec. 2026)

As of December 2026, this project has grown too large to manage without any formal structure.
Some development organization will be needed to properly handle all the subtasks
associated with each new feature.
The lifecycle of each feature from now on will look like the following:
1. A feature ticket is issued on the Github repository by me, Aria Choi.
2. The ticket will link to a finished page in the reference guide (e.g, https://achoidev.github.io/langTest/expressions/if_expressions.html).
3. Work will then be done on the ticket, which consists of:
    - Writing a series of test cases that tests the feature as described in the reference guide.
    - Implementing the feature in the compiler.
    - Making sure the implementation passes across all test cases, including the ones written for the feature.
    - Revising the reference guide to reflect the final product
4. The ticket will then be closed and archived.

Note that this process assumes the feature will be made from scratch. Tickets may report bugs or describe features that are already implemented. There will be exceptions to the pattern laid out, especially this early on in development.

The goal is to have a clear list of finished features that can be used to track the progress of this project. It is becoming too hard to separate incomplete and finished features.
The tickets should provide a clear record of what was completed and what still needs to be done.
