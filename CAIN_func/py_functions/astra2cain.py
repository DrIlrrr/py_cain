#================================================================
# AUTHORS: I. Drebot
# Convert electron beam profile from ASTRA to CAIN standart
#================================================================

def astra2cain(beam_file):
        

        import matplotlib.pyplot as plt
        import numpy as np
        import initial_param as p

        ### Constans
        Emass = 0.510e6;      #Electrons energy of rest
        Echarge = 1.60e-19;   # Charge of electron [c]


        data = np.loadtxt(beam_file)


        # remove first refefence particle
        referenze_Pz=data[0,5]
        data[0,5]=0
        # Longitudinal momentum[ev/c]
        Pzi=referenze_Pz+data[:,5]

        Pxi = data[:,3] # Momentum projections[ev/c]
        Pyi = data[:,4] # Momentum projections[ev/c]


        # remove first refefence particle
        # reference z0 in astra is ditance from the gun for cain we take beam at zero of IP point 
        referenze_z=0#data[0,2]
        data[0,2]=0
        # vector of initial bunch length [m]
        Z_deviation=data[:,2]

        p.bunch_length=np.std(Z_deviation)

        # vector of initial transvers electron beam size m
        X_deviation =data[:,0]-np.mean(data[:,0])
        Y_deviation =data[:,1]

        
        nm_macro=data[:,0].shape
        p.n_macro=nm_macro[0]
        macro_charge=data[:,7]*1e-9
        weight = macro_charge/Echarge*-1
        # Number electrons in bunch
        p.chargebunch=p.n_macro*macro_charge[0]


        # energy_deviation=p.beam_energy_MeV*1e6*(1+p.energy_spread*randn_for_all);
        # momentum = np.sqrt(energy_deviation**2-Emass**2);#/SPEED_OF_LIGHT;normalezd for cain % Momentum full aka Pi [ev/c]

        P_tot2=Pxi**2+Pyi**2+Pzi**2
        energy_deviation=np.sqrt(P_tot2+Emass**2)

        p.beam_energy_MeV=np.mean(energy_deviation)/1e6



        randn_for_all=np.random.randn(int(p.n_macro));
        randn_for_all=randn_for_all-np.mean(randn_for_all);

        #data for 2 first columns in cain standart data file
        K=2;         # for cain data output
        genname=1;   # for cain data output
        K0 = np.ones(int(p.n_macro))*K;
        genname0 = np.ones(int(p.n_macro))*genname;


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

        CAIN_phasespace=[K0, genname0, weight, Z_deviation, X_deviation, Y_deviation, 0*Z_deviation, energy_deviation, Pxi, Pyi, Pzi, Sx, Sy, Ss]
        #np.savetxt(NAME_FOR_OUTPUT_DIR + '/cain_tmp/beam.txt', list(zip(K0, genname0, weight0, Z_deviation, X_deviation, Y_deviation, 0*Z_deviation, energy_deviation, Pxi, Pyi, Pzi, Sx, Sy, Ss)), fmt=' %i    %i       %1.12e % 1.12e % 1.12e % 1.12e % 1.12e % 1.12e % 1.12e % 1.12e % 1.12e % 1.12e % 1.12e % 1.12e ');
        np.savetxt(p.NAME_FOR_GENERAL_OUTPUT_DIR+'/'+p.NAME_FOR_OUTPUT_DIR + '/e_beam.txt', list(zip(K0, genname0, weight, Z_deviation, X_deviation, Y_deviation, 0*Z_deviation, energy_deviation, Pxi, Pyi, Pzi, Sx, Sy, Ss)), fmt=' %i    %i       %1.12e % 1.12e % 1.12e % 1.12e % 1.12e % 1.12e % 1.12e % 1.12e % 1.12e % 1.12e % 1.12e % 1.12e ');
        import beam_stat
        beam_stat.beam_stat(p.NAME_FOR_GENERAL_OUTPUT_DIR+'/'+ p.NAME_FOR_OUTPUT_DIR + '/e_beam.txt')

        import shutil
        shutil.copy(p.NAME_FOR_GENERAL_OUTPUT_DIR+'/'+ p.NAME_FOR_OUTPUT_DIR + '/e_beam.txt',p.NAME_FOR_GENERAL_OUTPUT_DIR+'/'+ p.NAME_FOR_OUTPUT_DIR + '/cain_tmp/beam.txt')

