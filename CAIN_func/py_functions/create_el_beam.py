#================================================================
# AUTHORS: I. Drebot
# Create ideal (Gausian) electron beam (CAIN standart)
#================================================================

def create_el_beam():

        import matplotlib.pyplot as plt
        import numpy as np
        import initial_param as p

        # ### beam parameteres
        # n_macro=1e4;                  # Number of macroparticles
        # chargebunch = 250e-12;        # Charge per electrons bunch [c] pico->10^-12
        # beam_energy_MeV=50;           # initial beam energy MeV
        # energy_spread=0.0044;          # initial relative energy spread (not in [%])
        # norm_emit_x=0.42*1e-6;        # Normilized emittance x [m rad]
        # norm_emit_y=0.42*1e-6;        # Normilized emittance x [m rad]
        # sigma_e_x=20*1e-6;            # horizontal electron beam size [m]
        # sigma_e_y=20*1e-6;            # vertical electron beam size [m]
        # bunch_length=2.7e-4;          # intial bunch length [m]

        ### Constans
        Emass = 0.510e6;      #Electrons energy of rest
        Echarge = 1.60e-19;   # Charge of electron [c]

        # Number electrons in bunch
        number_electrons = p.chargebunch/Echarge;

        # Number of real particles in one macroparticle
        weight = number_electrons/p.n_macro;

        ##
        gamma=p.beam_energy_MeV*1e6/Emass;

        emit_x=p.norm_emit_x/np.sqrt(gamma**2-1);
        emit_y=p.norm_emit_y/np.sqrt(gamma**2-1);
        
        Betax=p.sigma_e_x**2/emit_x;
        Betay=p.sigma_e_y**2/emit_y;

        randn_for_all=np.random.randn(int(p.n_macro));
        randn_for_all=randn_for_all-np.mean(randn_for_all);

        # vector of initial electron beam energy
        energy_deviation=p.beam_energy_MeV*1e6*(1+p.energy_spread*randn_for_all);

        # vector of initial bunch length [m]
        Z_deviation = p.bunch_length*np.random.randn(int(p.n_macro))+p.shifting_electrons_s*np.zeros(int(p.n_macro));
        # vector of initial transvers electron beam size m
        X_deviation =p.sigma_e_x*np.random.randn(int(p.n_macro))+p.shifting_electrons_x*np.zeros(int(p.n_macro));
        Y_deviation =p.sigma_e_y*np.random.randn(int(p.n_macro))+p.shifting_electrons_y*np.zeros(int(p.n_macro));

        #data for 2 first columns in cain standart data file
        K=2;         # for cain data output
        genname=1;   # for cain data output
        K0 = np.ones(int(p.n_macro))*K;
        genname0 = np.ones(int(p.n_macro))*genname;
        weight0 = np.ones(int(p.n_macro))*weight;
        t =np.zeros(int(p.n_macro));       # for time of work cain

        # Creating momentum
        momentum = np.sqrt(energy_deviation**2-Emass**2);#/SPEED_OF_LIGHT;normalezd for cain % Momentum full aka Pi [Mev/c]

        X_prime=(p.sigma_e_x/Betax)*np.random.randn(int(p.n_macro));
        Y_prime=(p.sigma_e_y/Betay)*np.random.randn(int(p.n_macro));

        # Longitudinal momentum[Mev/c]
        Pzi = momentum/np.sqrt(1+X_prime**2+Y_prime**2);
        Pxi = X_prime*Pzi; # Momentum projections[Mev/c]
        Pyi = Y_prime*Pzi; # Momentum projections[Mev/c]

        # Creating polarizations
        Sx = np.zeros(int(p.n_macro));       # X polarizations
        Sy = np.zeros(int(p.n_macro));       # Y polarizations
        Ss = np.zeros(int(p.n_macro));       # s polarizations


        #  beam_property_initial=transpose([K0;genname0;weight0;0*bunch_length;Xdeviation;Ydeviation;bunch_length;energy_deviation;Pxi;Pyi;Pzi;Sx;Sy;Ss;]);
        #   colons=[K0;genname0;weight0;bunch_length;Xdeviation;Ydeviation;0*bunch_length;energy_deviation;Pxi;Pyi;Pzi;Sx;Sy;Ss];
        #   fid = fopen('exp.dat','w');
        #   fprintf(fid,' %i    %i       %1.12e % 1.12e % 1.12e % 1.12e % 1.12e % 1.12e % 1.12e % 1.12e % 1.12e % 1.12e % 1.12e % 1.12e \n',colons);
        #   fclose(fid);
        #  0  1         2     3    4    5    6     7      8         9       10    11 12 13
        #  K GEN NAME Weight T(m) X(m) Y(m) S(m) E(eV) Px(eV/c) Py(eV/c) Ps(eV/c) Sx Sy Ss
        # matlab
        #  1  2         3     4    5    6    7     8      9        10       11    12 13 14

        CAIN_phasespace=[K0, genname0, weight0, Z_deviation, X_deviation, Y_deviation, 0*Z_deviation, energy_deviation, Pxi, Pyi, Pzi, Sx, Sy, Ss]


        #np.savetxt(NAME_FOR_OUTPUT_DIR + '/cain_tmp/beam.txt', list(zip(K0, genname0, weight0, Z_deviation, X_deviation, Y_deviation, 0*Z_deviation, energy_deviation, Pxi, Pyi, Pzi, Sx, Sy, Ss)), fmt=' %i    %i       %1.12e % 1.12e % 1.12e % 1.12e % 1.12e % 1.12e % 1.12e % 1.12e % 1.12e % 1.12e % 1.12e % 1.12e ');
        np.savetxt(p.NAME_FOR_GENERAL_OUTPUT_DIR+'/'+p.NAME_FOR_OUTPUT_DIR + '/e_beam.txt', list(zip(K0, genname0, weight0, Z_deviation, X_deviation, Y_deviation, 0*Z_deviation, energy_deviation, Pxi, Pyi, Pzi, Sx, Sy, Ss)), fmt=' %i    %i       %1.12e % 1.12e % 1.12e % 1.12e % 1.12e % 1.12e % 1.12e % 1.12e % 1.12e % 1.12e % 1.12e % 1.12e ');

        import beam_stat
        beam_stat.beam_stat(p.NAME_FOR_GENERAL_OUTPUT_DIR+'/'+ p.NAME_FOR_OUTPUT_DIR + '/e_beam.txt')

        import shutil
        shutil.copy(p.NAME_FOR_GENERAL_OUTPUT_DIR+'/'+ p.NAME_FOR_OUTPUT_DIR + '/e_beam.txt',p.NAME_FOR_GENERAL_OUTPUT_DIR+'/'+ p.NAME_FOR_OUTPUT_DIR + '/cain_tmp/beam.txt')
