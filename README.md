# GEA Challenge - Data Analytics in Applications - Winter Term 2025/26
This project was developed as part of the GEA Challenge – Winter Term 2025/26 at TUM (Technical University of Munich). The goal is to ...
 - _tbd_
   - _tbd_


## Introduction
_< insert descriptive text here >_ 


## Tech Stack
_Add/Change [badges](https://github.com/Ileriayo/markdown-badges) if necessary._

![macOS](https://img.shields.io/badge/mac%20os-000000?style=for-the-badge&logo=apple&logoColor=white)
![Linux](https://img.shields.io/badge/Linux-FCC624?style=for-the-badge&logo=linux&logoColor=black)
![Windows](https://img.shields.io/badge/Windows-0078D6?style=for-the-badge&logo=windows&logoColor=white)

![Python](https://img.shields.io/badge/python-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54)
![MySQL](https://img.shields.io/badge/mysql-4479A1.svg?style=for-the-badge&logo=mysql&logoColor=white)
![SQLite](https://img.shields.io/badge/sqlite-%2307405e.svg?style=for-the-badge&logo=sqlite&logoColor=white)

![NumPy](https://img.shields.io/badge/numpy-%23013243.svg?style=for-the-badge&logo=numpy&logoColor=white) 
![Pandas](https://img.shields.io/badge/pandas-%23150458.svg?style=for-the-badge&logo=pandas&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-%23F7931E.svg?style=for-the-badge&logo=scikit-learn&logoColor=white)
![Matplotlib](https://img.shields.io/badge/Matplotlib-%23ffffff.svg?style=for-the-badge&logo=Matplotlib&logoColor=black)
![Streamlit](https://img.shields.io/badge/Streamlit-%23FE4B4B.svg?style=for-the-badge&logo=streamlit&logoColor=white)

![PyCharm](https://img.shields.io/badge/pycharm-143?style=for-the-badge&logo=pycharm&logoColor=black&color=black&labelColor=green)
![Anaconda](https://img.shields.io/badge/Anaconda-%2344A833.svg?style=for-the-badge&logo=anaconda&logoColor=white)

![Azure](https://img.shields.io/badge/azure-%230072C6.svg?style=for-the-badge&logo=microsoftazure&logoColor=white)
![Jupyter Notebook](https://img.shields.io/badge/jupyter-%23FA0F00.svg?style=for-the-badge&logo=jupyter&logoColor=white)

![Status](https://img.shields.io/badge/status-in%20development-yellow)

The project is implemented in Python and relies on Pandas, NumPy, and PyArrow
for data processing and Parquet file handling.

## Getting started

### 0) Prerequisites

Before setting up the project, make sure the following tools are installed on your system. These instructions cover **Windows**, **macOS**, and **Linux**.

#### A) Git

Git is required for cloning the repository and contributing via branches.

**Install Git**
- MacOS: Install via Homebrew: `brew install git`
- Windows: https://gitforwindows.org
- Linux (Debian/Ubuntu): `sudo apt install git`

**Configure Git (recommended)**
```bash
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"
````
#### B) Anaconda Navigator

Anaconda is a popular distribution for Python and R, especially for data science and machine learning tasks. It comes with a package manager called `conda` that simplifies package management and environment setup.

Check the following link for detailed instructions on how to install Anaconda Navigator on your operating system:
https://www.anaconda.com/products/navigator

After installation, make sure Conda is initialized for your shell:
```bash
conda init <your-shell> # e.g., bash, zsh, powershell, etc.
```

#### C) Python

Python is managed via Conda.  
The provided environment supports Python versions >= 3.9.

To check your Python version, run:
```bash
python --version

#### D) A code editor of your preference, e.g., 

 - [PyCharm](https://www.jetbrains.com/pycharm/) (Pro version accessible through TUM)
 - [VSCode](https://code.visualstudio.com/) (Free and very popular)
 - [Windsurf](https://windsurf.dev/) (Free and comes with AI assistance)

#### E) 
_tbd_

### 1) Clone the repository

Within your filesystem, navigate to the directory where you want the project to be stored and run:
```bash
git clone https://github.com/thomasgottle/daia-gea-challenge.git

cd daia-gea-challenge
```

### 2. Environment Setup

This project uses a Conda environment defined in `environment.yml`. 
The environment specifies compatible library versions to ensure reproducibility
and Parquet file compatibility. Update it with the following commands:

```bash
conda env create -f environment.yml

conda activate daia
```

### 3. How to contribute

After cloning the repository, follow these steps to make changes safely without touching `main` directly.

```bash
# Within your filesystem, navigate into the repository folder
cd daia-gea-challenge

# Create and switch to your own branch, e.g., dev-<your-initials>
git checkout -b <branch-name>

# After making some changes to the repository, add your changes (all files or specific files)
git add .                 # All the files (recommended)
git add <file-or-folder>  # Specific file or folder

# Commit your changes with a meaningful message
git commit -m "<commit-message>"

# Push your branch to the remote (required for pull request)
git push -u origin <branch-name>  # When you push a new branch for the first time (sets an upstream)
git push                          # For subsequent pushes
```

## Running the Streamlit App

The project includes an interactive Streamlit application located in the `streamlit/` directory. Streamlit allows you to build data-driven web interfaces in pure Python with minimal setup.

### What is Streamlit?

Streamlit is an open-source Python framework designed for quickly building and sharing data apps.  
Key features:
- Write apps using pure Python (no HTML/CSS/JS required)
- Live reload every time you change your script
- Built-in components like charts, tables, file uploaders, filters, and layout tools
- Perfect for prototyping dashboards, data analysis workflows, or lightweight UIs

> See also: Official Streamlit [Documentation](https://docs.streamlit.io/)


### How to start the Streamlit App

1. Ensure the provided Conda environment is activated:
   ```bash
   conda activate daia
   ```

2. Navigate to the project’s root directory:
   ```bash
   cd daia-gea-challenge
   ```

3. Start the Streamlit app:
   ```bash
   06_streamlit run 06_streamlit/gea-app.py
   ```

After running the command, your default browser will open the app automatically at:
```
http://localhost:8501
```

If it does not open automatically, simply visit the link manually.


## Repository Structure
- `data`: Contains all the data 
  - provided by GEA,
  - as well as any processed data generated during the analysis.
- `docs`: Contains PowerPoints, Excel Files, figures, tables, etc.
- `notebooks`: Contains all the notebooks provided by GEA
- `scripts`: Contains basic 'scratch'-like scripts for basic data processing, analysis, and visualization.
- `src`: _tbd_
- `streamlit`: Contains the Streamlit application code.
- `tests`: _tbd_


## Troubleshooting
_tbd_


## Authors 
Adrian Rahimi, adrian.rahimi@tum.de, 03804483 <br>
Florian Wissel, wissel.flo@tum.de, 03816552 <br>
Hugo Salvador Gonzalo, ge62bel@mytum.de, 03780291 <br>
Thomas Göttle, thomas.goettle@tum.de, 03745674

# Old README below 
<!-- # GEA Challenge - Data Analytics in Applications - Winter Term 2025/26

# GEA Challenge - Data Analytics in Applications - Winter Term 2025/26
This project was developed as part of the GEA Challenge – Winter Term 2025/26 at TUM (Technical University of Munich). The goal is to ...
 - _tbd_
   - _tbd_


## Introduction
_< insert descriptive text here >_ 


## Tech Stack
_Add/Change [badges](https://github.com/Ileriayo/markdown-badges) if necessary._

![macOS](https://img.shields.io/badge/mac%20os-000000?style=for-the-badge&logo=apple&logoColor=white)
![Linux](https://img.shields.io/badge/Linux-FCC624?style=for-the-badge&logo=linux&logoColor=black)
![Windows](https://img.shields.io/badge/Windows-0078D6?style=for-the-badge&logo=windows&logoColor=white)

![Python](https://img.shields.io/badge/python-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54)
![MySQL](https://img.shields.io/badge/mysql-4479A1.svg?style=for-the-badge&logo=mysql&logoColor=white)
![SQLite](https://img.shields.io/badge/sqlite-%2307405e.svg?style=for-the-badge&logo=sqlite&logoColor=white)

![NumPy](https://img.shields.io/badge/numpy-%23013243.svg?style=for-the-badge&logo=numpy&logoColor=white) 
![Pandas](https://img.shields.io/badge/pandas-%23150458.svg?style=for-the-badge&logo=pandas&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-%23F7931E.svg?style=for-the-badge&logo=scikit-learn&logoColor=white)
![Matplotlib](https://img.shields.io/badge/Matplotlib-%23ffffff.svg?style=for-the-badge&logo=Matplotlib&logoColor=black)
![Streamlit](https://img.shields.io/badge/Streamlit-%23FE4B4B.svg?style=for-the-badge&logo=streamlit&logoColor=white)

![PyCharm](https://img.shields.io/badge/pycharm-143?style=for-the-badge&logo=pycharm&logoColor=black&color=black&labelColor=green)
![Anaconda](https://img.shields.io/badge/Anaconda-%2344A833.svg?style=for-the-badge&logo=anaconda&logoColor=white)

![Azure](https://img.shields.io/badge/azure-%230072C6.svg?style=for-the-badge&logo=microsoftazure&logoColor=white)
![Jupyter Notebook](https://img.shields.io/badge/jupyter-%23FA0F00.svg?style=for-the-badge&logo=jupyter&logoColor=white)

![Status](https://img.shields.io/badge/status-in%20development-yellow)

## Getting started

### 0) Prerequisites

Before setting up the project, make sure the following tools are installed on your system. These instructions cover **Windows**, **macOS**, and **Linux**.

#### A) Git

Git is required for cloning the repository and contributing via branches.

**Install Git**
- MacOS: Install via Homebrew: `brew install git`
- Windows: https://gitforwindows.org
- Linux (Debian/Ubuntu): `sudo apt install git`

**Configure Git (recommended)**
```bash
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"
````
#### B) Anaconda Navigator

Anaconda is a popular distribution for Python and R, especially for data science and machine learning tasks. It comes with a package manager called `conda` that simplifies package management and environment setup.

Check the following link for detailed instructions on how to install Anaconda Navigator on your operating system:
https://www.anaconda.com/products/navigator

After installation, make sure Conda is initialized for your shell:
```bash
conda init <your-shell> # e.g., bash, zsh, powershell, etc.
```

#### C) Python 3.13 

Python is usually managed through Conda, so a separate system installation is not required. 
To check your Conda Python version, run:
```bash
python --version
```

#### D) A code editor of your preference, e.g., 

 - [PyCharm](https://www.jetbrains.com/pycharm/) (Pro version accessible through TUM)
 - [VSCode](https://code.visualstudio.com/) (Free and very popular)
 - [Windsurf](https://windsurf.dev/) (Free and comes with AI assistance)

#### E) 
_tbd_

### 1) Clone the repository

Within your filesystem, navigate to the directory where you want the project to be stored and run:
```bash
git clone https://github.com/thomasgottle/daia-gea-challenge.git

cd daia-gea-challenge
```

### 2. Environment Setup

This project uses a Conda environment defined in `environment.yml`. Update it with the following commands:

```bash
conda env create -f environment.yml

conda activate daia
```

### 3. How to contribute

After cloning the repository, follow these steps to make changes safely without touching `main` directly.

```bash
# Within your filesystem, navigate into the repository folder
cd daia-gea-challenge

# Create and switch to your own branch, e.g., dev-<your-initials>
git checkout -b <branch-name>

# After making some changes to the repository, add your changes (all files or specific files)
git add .                 # All the files (recommended)
git add <file-or-folder>  # Specific file or folder

# Commit your changes with a meaningful message
git commit -m "<commit-message>"

# Push your branch to the remote (required for pull request)
git push -u origin <branch-name>  # When you push a new branch for the first time (sets an upstream)
git push                          # For subsequent pushes
```

## Running the Streamlit App

The project includes an interactive Streamlit application located in the `06_streamlit/` directory. Streamlit allows you to build data-driven web interfaces in pure Python with minimal setup.

### What is Streamlit?

Streamlit is an open-source Python framework designed for quickly building and sharing data apps.  
Key features:
- Write apps using pure Python (no HTML/CSS/JS required)
- Live reload every time you change your script
- Built-in components like charts, tables, file uploaders, filters, and layout tools
- Perfect for prototyping dashboards, data analysis workflows, or lightweight UIs

> See also: Official Streamlit [Documentation](https://docs.streamlit.io/)


### How to start the Streamlit App

1. Ensure the provided Conda environment is activated:
   ```bash
   conda activate daia
   ```

2. Navigate to the project’s root directory:
   ```bash
   cd daia-gea-challenge
   ```

3. Start the Streamlit app:
   ```bash
   06_streamlit run 06_streamlit/gea-app.py
   ```

After running the command, your default browser will open the app automatically at:
```
http://localhost:8501
```

If it does not open automatically, simply visit the link manually.


## Repository Structure
- `data`: Contains all the data 
  - provided by GEA,
  - as well as any processed data generated during the analysis.
- `docs`: Contains PowerPoints, Excel Files, figures, tables, etc.
- `notebooks`: Contains all the notebooks provided by GEA
- `scripts`: Contains basic 'scratch'-like scripts for basic data processing, analysis, and visualization.
- `src`: _tbd_
- `06_streamlit`: Contains the Streamlit application code.
- `05_tests`: _tbd_


## Troubleshooting
_tbd_


## Authors 
Adrian Rahimi, adrian.rahimi@tum.de, 03804483 <br>
Florian Wissel, wissel.flo@tum.de, 03816552 <br>
Hugo Salvador Gonzalo, ge62bel@mytum.de, 03780291 <br>
Thomas Göttle, thomas.goettle@tum.de, 03745674