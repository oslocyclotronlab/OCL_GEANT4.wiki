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
described in Ref. . However, in order to unfold the detected photon
spectrum, *R* must be known. The process of simulating the response is
separated in three steps: first, we must simulate what the detected
photon spectrum looks like for a range of emitted photon energies. Then,
these files must be transformed into the appropriate format, so that we
finally can stack them together and construct *R*.

## Simulating the response using Geant4

The whole geometry of the experimental setup at OCL using OSCAR has been
implemented in Geant4, which is a library for simulating how particles
travel through matter . (More information on the implementation of the
experimental setup can be found in Ref. .) To create the response
matrix, you need to simulate how monoenergetic incident *γ* rays
interact with the experimental setup – which you can easily do in
Geant4. This is illustrated in fig. [\[fig:gama\_spec\_both\]][1]. What
we’re going to do, is to ask Geant4 the question: "if photons with
energy *E*<sub>inc</sub> (Fig. [\[fig:gamma\_spec\_unf\]][2]) are
emitted inside the experimental setup, what photon energies
*E*<sub>out</sub> (Fig. [\[fig:gamma\_spec\]][3]) do we measure?". We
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



