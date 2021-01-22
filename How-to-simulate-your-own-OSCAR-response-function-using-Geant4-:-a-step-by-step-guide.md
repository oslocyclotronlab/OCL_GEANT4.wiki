# Introduction

Say you need to simulate your own response function for the OCL
experimental setup. You have an idea what the response function is, but
have never interacted with it to any larger extent than making sure it
is properly imported in OMpy. If this sounds like you, then this
document will give you a kick-start on your response function journey.
Though nowhere near a complete guide (expect to do a fair amount of
Googling yourself before you’re done), we aim to both explain what is
going on each step along the way, and give you the most important
terminal commands to ease the process.

Please let us know if you find mistakes in this very crude how-to guide.
Also, the authors have conducted this on macOS and Linux machines - if
you use Windows, you’re on your own.

# Overview

We have learned from FYS4505 that photons interact with matter in
different ways, and thus the incoming photon spectrum and the detected
photon spectrum deviate by the the detector array response function *R*.
In order to correct the detected spectrum and obtain the incoming
spectrum, a technique called unfolding is often used. This is further
described in Refs. [[Blobel2013]](#Blobel2013), 
[[Choudalakis2012]](#Choudalakis2012) and 
[[Guttormsen1996]](#Guttormsen1996). However, in order to unfold the detected photon
spectrum, *R* must be known. The process of simulating the response is
separated in three steps: 
1. we must simulate what the detected
   photon spectrum looks like for a range of emitted photon energies. 
2. Then, these files must be transformed into the appropriate format.
    - You might need to veryif that the simulations work well
3. Finally can stack them together and construct *R*.

**TOC** 
- [Introduction](#introduction)
- [Overview](#overview)
  * [Simulating the response using Geant4](#simulating-the-response-using-geant4)
  * [A: Running Geant4 remotely](#a--running-geant4-remotely)
    + [Accessing `isotop`](#accessing--isotop-)
    + [Sourcing ROOT and Geant4](#sourcing-root-and-geant4)
    + [Cloning and building the OCL experimental setup](#cloning-and-building-the-ocl-experimental-setup)
    + [Running Geant4](#running-geant4)
  * [B: Running Geant4 locally](#b--running-geant4-locally)
- [Extracting the simulated spectra](#extracting-the-simulated-spectra)
- [Assemble detector response](#assemble-detector-response)
- [Importing to OMpy](#importing-to-ompy)
- [Verification](#verification)
- [References](#references)

<small><i><a href='http://ecotrust-canada.github.io/markdown-toc/'>Table of contents generated with markdown-toc</a></i></small>

## Simulating the response using Geant4

The whole geometry of the experimental setup at OCL using OSCAR has been
implemented in Geant4, which is a library for simulating how particles
travel through matter [[Geant4]](#Geant4). (More information on the implementation of the
experimental setup can be found in Ref. [[Zeiser2020]](#Zeiser2020).) To create the response
matrix, you need to simulate how monoenergetic incident *γ* rays
interact with the experimental setup – which you can easily do in
Geant4. What
we’re going to do, is to ask Geant4 the question: "if photons with
energy *E*<sub>inc</sub> are
emitted inside the experimental setup, what photon energies
*E*<sub>out</sub> do we measure?". We
need to do this for all energies *E*<sub>inc</sub> that OSCAR detects,
so typically: *E*<sub>inc</sub> ∈ \[50, 10000\] keV. (Here, you can
already see the skeleton of *R*: if we put *E*<sub>inc</sub> on the
*y*-axis and *E*<sub>out</sub> on the *x*-axis, we have a matrix which
tells us what energies we measure, given a emitted photon...) It should
also be noted that here we assume that Geant4 accurately represents how
the photons interact with the experimental setup. To verify this, one
must measure photon sources of various energies (like <sup>60</sup>Co,
<sup>133</sup>Ba) and compare the measured spectra to Geant4
simulations.

| ![gamma_spec_fold](https://github.com/oslocyclotronlab/OCL_GEANT4/wiki/img/gamma_spec_true.png)<br>![gamma_spec_fold](https://github.com/oslocyclotronlab/OCL_GEANT4/wiki/img/gamma_spec_fold.png) |
|:--:| 
|  *upper)* illustrates the incoming photon spectrum from a monoenergetic source, and *lower)* illustrates of the measured spectrum detector. |


There’s some work before you’ll be able to simulate photons in Geant4,
though. First, you need a way to run Geant4. There are a couple of ways
to how you could do this:

1.  (Recommended) If you only need to do slight changes to the
    experimental setup (switching SiRi backward/forward position,
    changing OSCAR distance...), you can run Geant4 remotely on a
    machine which already has everything installed. NB: visualization is
    not possible.

2.  If you need to do significant changes to the experimental setup
    (changing position of frames etc) where you need the visualization
    to make sure it still works propperly, you need to install and run
    Geant4 locally. Here you can visualize the changes you have
    implemented in the setup. NB: might take a lot of time to install.

## A: Running Geant4 remotely

The data machine named `isotop` already has Geant4 (and everything else
you need) installed. The only things you need to do is to get access to
`isotop`, and then build the OCL experimental setup. 

For very larger computations, consider using e.g. the `saga` 
super-computer. Examples of submission scripts are provided in the repo. 

### Accessing `isotop`

First, if you don’t already have access to isotop, email IT-hjelp
(`it-hjelp@fys.uio.no`), give your username, and ask for remote access
to `isotop.uio.no`. It might take some hours before the access is
"activated".

Open a terminal. If you’re not connected to eduroam, ssh to UiO-world by
entering the command below (use your own username):

`ssh -Y username@login.uio.no`

You will also be asked to type your password.

Alternatively, you could use a VPN to UiO. Then (or, if you’re already
on eduroam), log in remotely on isotop:

`ssh -Y username@isotop.uio.no`

You should now be in your "Home folder" on an UiO computer. Assume that
we want to work on a disk that is mounted as `/scratch`, which is quite
a bit higher up in the file system. Do:

`cd /scratch`

to enter scratch. If you type `ls` in "scratch", it looks something
like:

        [dortheg@isotop scratch]$ ls
        dortheg  francesco  geant4.10.06-build    geant4.10.06.p01
        fabio    frank      geant4.10.06-install  geant4.10.06.p01.tar.gz

Make your own folder here, e.g naming it after your username:

`mkdir username && cd username`

### Sourcing ROOT and Geant4

Even though Geant4 and ROOT are installed on `isotop`, we need to tell the
computer where the programs (so to say) are localized. Enter these three
commants into the terminal:

`scl enable devtoolset-8 "bash"`

`source /scratch/geant4.10.06-install/bin/geant4.sh`

`source /scratch2/root6/bin/thisroot.sh`

You need to do this every time you sign into `isotop`. (Alternatively, you
can add the steps to your `.bashrc` file. I never got the scl
enable-command to function in my `.bashrc` file though...)

### Cloning and building the OCL experimental setup

The implemenation of the OCL experimental setup is available on GitHub
(here: [OCL/Geant4](https://github.com/oslocyclotronlab/OCL_GEANT4)). To clone and
build the repository in your folder on isotop, do this (If you plan on
significant changes, you should consider a fork instead):

`git clone https://github.com/oslocyclotronlab/OCL_GEANT4.git`

`cd OCL_GEANT4/OscarBuild`

`cmake3 ../OCL`

`make`

And then you should be set up!

NB: If you are doing this on your private computer, you need to gave
`git lfs` (large file storage) installed. Installation guide [here](
https://docs.github.com/en/github/managing-large-files/installing-git-large-file-storage),
and then do `git lfs pull` in your `OCL_GEANT4` folder.

### Running Geant4

In order to get a simulation running, you must give macro commands that
tell Geant4 what it should simulate. There are two options. If you want
to run in visualization mode (where you see the experimental setup, if
everything is installed), then you type

`./OCL`

and then the type in the macro commands. The other option is to run in
batch mode, where you create a macro script `script.mac` containing all
the command and then run it using

`./OCL script.mac`

The macro scripts can be divided two: one part defining the geometry of
the setup (where you explain to Geant4 which detectors at which
distances you should use) and the event generation (where you give the
characteristics of the source like size of source and photon energy). In
the `/OCL/` folder, some example scrips are provided which you could
modify to your needs. An example of a geometry macro is given in
`setupradsource.mac`:

``` sh
/OCL/det/useCSGOldTC  false
/OCL/det/useCSGOldTarget  false
/OCL/det/useCSGRadSource  true
/OCL/det/useCSGSiRi false

/OCL/det/useCADTargetChamber true
/OCL/det/useCADFrameOuter true
/OCL/det/useCADSiRi true
# in Franks measurement, he taped the source directly on the
# wheel -- no
/OCL/det/useCADTargetsOnWheel false
```

This can then be imported into another macro where the photon source
also is defined:

``` sh
/control/execute setup_rad_source.mac

/run/initialize

#Define what soure we want
/gps/particle gamma
/gps/number 1

/gps/pos/type Plane
/gps/pos/type Plane
/gps/pos/shape Ellipse 
/gps/pos/centre 0. 0. 0. mm
/gps/pos/halfx 0.75 mm 
/gps/pos/halfy 1.25 mm
/gps/energy 7000.0 keV
/gps/ang/type iso 

/OCL/setOutName ../data/execute_7000keV.root 
/run/beamOn 10
```

The script above simulates events where one (`/gps/number 1`) *γ* ray
(`/gps/particle gamma`) of 7 MeV is emitted simultaneously -- here one  *γ*
-- , and then this is simulated ten times (`/run/beamOn 10`). (Try running it
and see if you get the output ROOT file!)

The OCL-specific macro commands (for changing LaBr<sub>3</sub>
target-detectors distances, placement of SiRi etc) are found [here](
https://htmlpreview.github.io/?https://github.com/oslocyclotronlab/OCL_GEANT4/blob/master/docs/_OCL_.html).
.

A list of some useful Geant4 macro command are found [here](
https://geant4-userdoc.web.cern.ch/UsersGuides/ForApplicationDeveloper/html/GettingStarted/generalParticleSource.html#macro-commands).

However, running this script by hand for a range of photon energies is
not viable. Create a Python (or something else) script that runs Geant4
for the *E*<sub>inc</sub> you are interested in, for example
 ∈ \[50, 10000\] keV with 10 keV bins (You could also run with larger bins and then interpolate between
them later). The file
`Oscarbuild/grid_response.py` is one example, another is `execute_grid.py`
found [here](
https://github.com/dortheg/OCL_GEANT4/tree/master/OscarBuild). (A very
hacky non-parallelized script, where python manually writes a new macro
script for each incoming energy, then runs it from the command line...
but if it works, it ain’t stupid)

We recommend that you use up to *N* = 10<sup>6</sup> iterations
(`/run/beamOn N`) when actually constructing the response, but this will
take \*ages\*. (Or a progressive increase: The higher the gamma-energy,
the more iterations are necessary to get good statistics.) 
Use far fewer iterations the first time you run to test
that everything works.

The simulations will die when you are signed out from `isotop`. To keep
the simulation running, even if you are signed out, do the following:

```
screen
<*start simulation, eg*> python execute_grid.py
<*Press Ctrl-A Ctr-D (detaches your screen)*>
<*When you come back / sign in later, type*> screen
```

Then you’re taken back to the detached screen you left. Alternatively,
you could use `tmux`.

## B: Running Geant4 locally

If you need the visualization, then you need to install and run
everything locally. You need to have downloaded & installed `ROOT`,
`XercesC` and `ICU`. Follow the guide for how to install Geant4 [here](
http://www.hep.ucl.ac.uk/pbt/RadiotherapyWorkbook/index.php/Installing_Geant4),
but when running cmake use the following command (where you switch out
the relevant parts):

`cmake -D CMAKE_INTSTALL_PREFIX=/path/to/Geant4-install -D GEANT4_INSTALL_DATA=ON -D GEANT4_USE_OPENGL_X11=ON -D GEANT4_INSTALL_EXAMPLES=ON -D BUILD_SHARED_LIBS=ON -D XERCESC_ROOT_DIR=/path/to/xercesc-install GEANT4_USE_GDML=ON XERCESC_INCLUDE_DIR=/path/to/xercesc/include /path/to/geant4.10.0y`

*Further Notes*:  
- Geant4 version:   
    The OCL experimental setup files is written to work with Geant v.10.05,
    you must implement some minor changes if you have a later version of
    Geant4. E.g commenting out the `# include "G4OpticalProcessIndex.hh"` in
    `OCLPhysicsList.cc`, as this header is not a part of Geant4 v.10.06
    onwards (and is /by default/ not used, so you may safely remove it).
- Visualization:  
  For visualization purposes, we recommend QT:
  `-D GEANT4_USE_QT=On`
- Geometry:  
    When changing the geometry (in the source code and not just using
    the predefined macro commands), you have to check manually that things
    still work! You should always run:

    `geometry/test/run`

    However, due to the implementation of the CAD files (have/should be
    "parallel worlds"), overlaps between anything implemented in different
    parallel worlds will not(!) be detected. The geometry is only checked as
    ‘mass world‘ level. In practise, this means that you can have a big
    overlap e.g. of the target chamber and the detectors, but
    ‘geometry/test/run‘ will not detect this. One has to verify the absence
    of the overlap manually (visually).



# Extracting the simulated spectra

(Here we use MAMA as a file format; you *don't* need to have it installed.)

When you are done with the Geant4-simulations, you should have a lot of
`.root` files. If you followed the example script, all are named in
accordance to the naming convention: `grid_*\*energy\**keV_n*\*iterations\**.root`.

I (Dorthea) prefer to do the rest of these steps locally, so if you ran Geant4
using isotop, please repeat the steps in 
**Cloning and building the OCL experimental setup** on
your local computer to import the software you need to construct the
response. Furthermore, transfer all the `.root` files from isotop to the
`OCLGEANT4/data` repository (e.g. by using http://filemail.com - you can
open a browser from the terminal in isotop by entering the command
`gnome-open http://filemail.com`).

When all the `.root` files are in `OCLGEANT4/data` on your local
computer, run the following command:

`root -l export_hist_short.C`

This will process all the `.root` files and save all the spectra in mama
format, in the `mama_spectra` folder. There are two sets of spectra: the
usual ones (labelled `grid_*\*energy\**keV_n*\*iterations\**.root.m`) and some with
"FWHM"-extention to their name. As Geant4 doesn’t simulate elecronics,
the simulated photon peaks are very sharp. In the FHWM-mama-files, the
spectra have been smeared with the resolution of OSCAR to produce more
realistic spectra. The smeared spectra are for comparison to source
measurements taken with OSCAR. However, next step is also able to smear
the spectra; so here you can just ignore the FHWM-mama-files.

**Alternative**: 
Fabio prefers to transfer less data from the remote machine, so he'd 
use `export_hist_short.C` on the remote machine (e.g. `isotop`) and
only transfer the results instead.

# Assemble detector response

The final step is to stack all the individual photon spectra on top of
each other to create *R*. This is done with the script
`analysis/spec_to_mat.py`, and the response matrices are stored in the
`response_export` directory. Remember that the Geant4 simulations add 
the counts from all the detectors together in one spectrum!

The responses whose names include `efficiency` are normalized to the
detector efficiency, and you thus do not have to multiply with the
detector efficiency after unfolding. Use this one if you don’t use the
Compton subtraction method. The ones labelled `normalized_1` are
normalized to 1, and you have to correct for the detector efficiency
when unfolding later. Use this if you use the Compton subtraction
method. (see Ref. for an explanation of the Compton subtraction method).

Further notes:
- Here the spectra are also broadened by the detector resolution, as 
  Geant4 cannot properly account for these effects (a very short
  discussion is included in [[Zeiser2020]](#Zeiser2020)).
- For the Compton subtraction method, a table with the efficiencies 
  as to be provided. This is *probably* the `efficiencies.csv` table
- If you want to *use fewer simulations* and/or use the *interpolation*
  method of [[Guttormsen1996]](#Guttormsen1996), the 
  `export_response_mama` branch has a modification of the 
  `spec_to_matrix.py` script that will provide all necessary files. See
  [here](https://github.com/oslocyclotronlab/OCL_GEANT4/blob/export_response_mama/data/analysis/spec_to_matrix.py).
- If you want to do this on a detector-by-detector level, some more work 
  will have to be done. The computation part is rather straight forward,
  *but* the simulations don't account for differences in the PMTs
  and manufacturing differences in the crystals. This seems to
  even out when studying the *average* or *summed* response of the array. 

| ![response](https://github.com/oslocyclotronlab/OCL_GEANT4/wiki/img/response.png)<br>![projection](https://github.com/oslocyclotronlab/OCL_GEANT4/wiki/img/response_py.png) |
|:--:| 
|  Plot of the simulated response matrix and a projection of *E*<sub>inc</sub>=3500 keV.  Our convention here is that *E*<sub>inc</sub> is on the y-axis, *E*<sub>out</sub> on the x axis. The scipt for plotting is available [here](img/plot_response.py) |


# Importing to OMpy

Finally, the response is ready to be imported into OMpy. If you used 10
keV bins (or some other small binning), there is no need to interpolate
the response (if your binning was 200 keV, on the other hand, you’d want
to interpolate.) (Insert an example response here). This is how to load
the response into OMpy without interpolation:

``` python
response_matrix =om.Matrix("../path/to/response_export/response_squarecut_50keV_10.000keV_efficiency.txt")
unfolder = om.Unfolder(response=response_matrix)
unfolder.use_compton_subtraction = False
```

The response matrix and the matrix you want to unfold must have the same
dimentions, so rebin the raw spectrum if different binning:

``` py
raw.rebin(axis="Eg", mids=response_matrix.Eg)
```

Finally, unfold:

``` py
unfolded = unfolder(raw_positive)
```

Congratulations!

You have now simulated and assembled your own response function, and
used it to unfold a photon spectrum :-)

# Verification

- For changes to the geometry beyond using the predefined macros,
  see note on the verification above. 
- When changing the geometry, you need to verify yourself that the 
simulated spectra make sense. This can e.g. be achieved by
comparison to source and some inbeam spectra. 
Ref. [[Zeiser2020]](#Zeiser2020) contains more information on this.


# References
- <a id="Blobel2013">*[Blobel2013]*</a> Blobel, V. Unfolding. Data Analysis in High Energy Physics,  Wiley-VCH Verlag GmbH & Co. KGaA, 2013, 187-225. DOI: https://doi.org/10.1002/9783527653416.ch6 

- <a id="Choudalakis2012">*[Choudalakis2012]*</a> G. Choudalakis, Fully bayesian unfolding. (2012) arXiv: http://arxiv.org/abs/1201.4612v4

- <a id="Guttormsen1996">*[Guttormsen1996]*</a>  M. Guttormsen, T. S. Tveter, L. Bergholt, F. Ingebretsen, and J. Rekstad: The unfolding of continuum y-ray spectra. Nucl. Instrum. Methods Phys. Res. A, volume 374:371–376 (1996). DOI: https://doi.org/10.1016/0168-9002(96)00197-0

- <a id="Geant4">*[Geant4]*</a>  S. Agostinelli et. al: Geant4 - a simulation toolkit. Physics Research A, volume 506:250–303 (2003). DOI: https://doi.org/10.1080/10506890701404297

- <a id="Zeiser2020">*[Zeiser2020]*</a> F. Zeiser, G. Tveten, F. Bello Garrote, M. Guttormsen, A. Larsen, V. Ingeberg, A. Görgen, and S. Siem: The γ-ray energy response of the Oslo Scintillator Array OSCAR. Nucl. Instrum. Meth. A, volume 985:164678 (2021). DOI: https://doi.org/10.1016/j.nima.2020.164678
