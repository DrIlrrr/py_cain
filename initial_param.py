#================================================================
# AUTHORS: I. Drebot
# Initial parameters for CAIN
#================================================================

# NAME_FOR_GENERAL_OUTPUT_DIR='test_linear_ASTRA_H5_1000_RESULT_SIMULATION_STAR_LOW_20_MeV_10k';
NAME_FOR_GENERAL_OUTPUT_DIR='STAR_22_11_2026_500';
NAME_FOR_OUTPUT_DIR='out';

stat_increase=500 #for paralell must be N*5.   if stat_increase=1,2,3,4,5 then only one CAIN process will be used. If stat_increase>5 then 5 paralel process will be used.  


# astra_beam_file='astra_low_energy_50_MeV_5_03_24/pls-start.1890.001'

defocusing_parameter=1.0; #defocusing parameter

###  Electrons beam parameteres
n_macro=1e6;             # Number of macroparticles
chargebunch = 100e-12;   # Charge per electrons bunch [C] pico->10^-12 femto->10^-15
beam_energy_MeV=82.2;     # initial beam energy MeV
energy_spread=2.7*1e-3;  # initial relative energy spread (not in [%])
norm_emit_x=5e-6;      # Normilized emittance x [m rad]
norm_emit_y=5e-6;      # Normilized emittance x [m rad]
sigma_e_x=325e-6;         # horizontal electron beam size [m]
sigma_e_y=325e-6;         # vertical electron beam size [m]
bunch_length=600e-6;     # intial bunch length [m]

shifting_electrons_x = 0;  #
shifting_electrons_y = 0;  #
shifting_electrons_s = 0;  #
shifting_electrons_t = 0;  #shifting_electrons_t;  %

### LASER parameteres
angle_deg=5;               # in degree
pulseE=0.4;           #laser puse energy [J]
sigLrx=300;                 #/2; % given in [mu m] micro meter like 2 weist w0=28;
sigLry=300;                 #/2; % given in [mu m] micro meter like 2 weist w0=28;
laserwl=1030;               # laser wavelenth [nm] nano meters
sigt=1;                    #pulse length [ps]
shifting_laser_x = 0;  #
shifting_laser_y = 0;  #
shifting_laser_s = 0;  #
shifting_laser_t = 0;  #shifting_laser_t;  %

NPH=0; #is Maximum number of laser photons to be absorbed in one process NPH=0 linear, NPH>= 1, use nonlinear formula.

N_t_steps=2*250; #Number of time steps for linear can be 250-300 for non-linear bigger

## colimator parameters
distance_to_colimator = 3; # distance from IP to colimator [m]
collimator_aperture = 5e-3; # radius of callimator window [m]
collimator_displasment_x =0*1e-2; # collimator displasment in x [m]
collimator_displasment_y =0*1e-2; # collimator displasment in y [m]



#STOKES=[0 0 1];% linear
STOKES_1=0;
STOKES_2=0;
STOKES_3=1;


## save electrons after collision
save_el_data=0; # 0 - no, 1 - yes