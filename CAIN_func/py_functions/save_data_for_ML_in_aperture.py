#================================================================
# AUTHORS: I. Drebot
# Plot specrums of scattered photons
#================================================================

def save_data_for_ML_in_aperture():

        import matplotlib.pyplot as plt
        import numpy as np
        import math as m
        import zipfile
        import initial_param as p
        # import zipfile
        import h5py

        #load from H5
        hf = h5py.File(p.NAME_FOR_GENERAL_OUTPUT_DIR+'/'+p.NAME_FOR_OUTPUT_DIR  + '/data.h5', 'r')
        x_phot=np.array(hf.get('X_deviation'))
        y_phot=np.array(hf.get('Y_deviation'))
        z_phot=np.array(hf.get('Z_deviation'))
        xp_phot=np.array(hf.get('Pxi'))
        yp_phot=np.array(hf.get('Pyi'))
        zp_phot=np.array(hf.get('Pzi'))
        Sx=np.array(hf.get('Sx'))
        Sy=np.array(hf.get('Sy'))
        Sz=np.array(hf.get('Ss'))
        weigth=np.max(np.array(hf.get('weight0')))
        full_spectrum=np.array(hf.get('energy_deviation'))/1e3

        # #load from zip
        # archive = zipfile.ZipFile(p.NAME_FOR_GENERAL_OUTPUT_DIR+'/'+p.NAME_FOR_OUTPUT_DIR  + '/photons_beam.zip', 'r')
        # ph=np.loadtxt(archive.open('photons_data.txt'))

        # #load from txt
        # # ph  = np.loadtxt(p.NAME_FOR_GENERAL_OUTPUT_DIR+'/'+ p.NAME_FOR_OUTPUT_DIR + '/photons_data.txt')
        # #ph  = np.loadtxt(p.NAME_FOR_OUTPUT_DIR + '/cain_tmp/cain_output_photons_2.dat', skiprows=1)

        # #  0  1         2     3    4    5    6     7      8         9       10    11 12 13
        # #  K GEN NAME Weight T(m) X(m) Y(m) S(m) E(eV) Px(eV/c) Py(eV/c) Ps(eV/c) Sx Sy Ss
        # # matlab
        # #  1  2         3     4    5    6    7     8      9        10       11    12 13 14

        # x_phot=ph[:,4];
        # y_phot=ph[:,5];
        # z_phot=ph[:,6];
        # xp_phot=ph[:,8];
        # yp_phot=ph[:,9];
        # zp_phot=ph[:,10];
        # Sx=ph[:,11];
        # Sy=ph[:,12];
        # Sz=ph[:,13];

        # weigth=np.max(ph[:,2])

        # full_spectrum=ph[:,7]/1e3;



        ## phot_angle

        phot_angle=np.sign(xp_phot)*np.arctan(np.sqrt(xp_phot**2+yp_phot**2)/zp_phot);


        ## with line
        # propogate beam to collimator
        x_l_col=x_phot+(xp_phot/zp_phot)*p.distance_to_colimator
        y_l_col=y_phot+(yp_phot/zp_phot)*p.distance_to_colimator


        col=np.where((x_l_col-p.collimator_displasment_x)**2+(y_l_col-p.collimator_displasment_y)**2 < p.collimator_aperture**2);

        # col=np.where(abs(phot_angle) < theta);

        sp_col=np.squeeze(full_spectrum[col]);

        N_eV=1000; #width of bin in eV

        nbin_plot=int(np.floor(max(sp_col)-min(sp_col))*(1000/N_eV));# nbin to make spectrum per KeV

        xs=np.linspace(min(sp_col),max(sp_col),num=int(nbin_plot));

        counts, bins = np.histogram(sp_col, bins=int(nbin_plot));

        #spectrum for ML saved as standart histogram were range is lim for it
        counts2, bins2 = np.histogram(sp_col, bins=200,range=(0,200));
        plt.grid(True, alpha=0.75)

        # plt.hist(bins[:-1], bins, weights=counts*weigth,alpha=0.7, rwidth=0.9,range=(0,200))


        plt.plot(counts2*weigth,'-o')
        plt.plot(xs,counts*weigth,'x')
        plt.xlabel('Photon energy [keV]', size=16)
        plt.ylabel(r'$dN/dE$ per '+str(N_eV/1e3)+r'$\;[keV]$', size=16)
        plt.title(r'$collimated\;in\;R_{col}$='+str(p.collimator_aperture)+r'$\;at\;L$='+str(p.distance_to_colimator), size=16)
        # plt.show()
        plt.savefig(p.NAME_FOR_GENERAL_OUTPUT_DIR+'/'+ p.NAME_FOR_OUTPUT_DIR + '/ML_COL_Sp_5.png')
        plt.close()
        # np.savetxt(p.NAME_FOR_OUTPUT_DIR + '/ML_Sp_5.txt', list(zip(counts2*weigth p.chargebunch p.beam_energy_MeV p.energy_spread p.norm_emit_x p.norm_emit_y p.sigma_e_x p.sigma_e_y p.bunch_length)), fmt='% 1.12e % 1.12e % 1.12e % 1.12e % 1.12e % 1.12e % 1.12e % 1.12e % 1.12e');
        # np.savetxt(p.NAME_FOR_OUTPUT_DIR + '/ML_Sp_5.txt', list(zip(counts2*weigth p.chargebunch)), fmt='% 1.12e % 1.12e');
        hist_dat=[counts2*weigth]
        initial_data= [1111111111111, p.chargebunch, p.beam_energy_MeV, p.energy_spread, p.norm_emit_x, p.norm_emit_y, p.sigma_e_x, p.sigma_e_y, p.bunch_length, p.shifting_electrons_x,p .shifting_electrons_y, p.shifting_electrons_s, p.shifting_electrons_t, 2222222222222, p.angle_deg, p.pulseE, p.sigLrx, p.sigLry, p.laserwl, p.sigt, p.shifting_laser_x, p.shifting_laser_y, p.shifting_laser_s, p.shifting_laser_t, p.distance_to_colimator, p.collimator_aperture, p.collimator_displasment_x, p.collimator_displasment_y ]
        
        arr = np.concatenate((np.squeeze(hist_dat),np.squeeze(initial_data))) #add initial_dat to the end to hist_dat 1111111111111 is separator

        np.savetxt(p.NAME_FOR_GENERAL_OUTPUT_DIR+'/'+ p.NAME_FOR_OUTPUT_DIR + '/ML_COL_Sp_5.txt', list(zip(arr)), fmt='% 1.12e');


        import os
        if os.stat(p.NAME_FOR_GENERAL_OUTPUT_DIR+'/'+ 'ML_COL.dat').st_size == 0:
           dataset=arr
           np.savetxt(p.NAME_FOR_GENERAL_OUTPUT_DIR+'/'+ 'ML_COL.dat', arr, delimiter=" ", fmt="% 1.12e")
        else:
           dataset = np.genfromtxt(p.NAME_FOR_GENERAL_OUTPUT_DIR+'/'+ 'ML_COL.dat')
           if np.shape(dataset.shape)[0]==1:
               result = np.vstack((dataset, arr))
               np.savetxt(p.NAME_FOR_GENERAL_OUTPUT_DIR+'/'+ 'ML_COL.dat', np.transpose(result), delimiter=" ", fmt="% 1.12e")
           else:
               dataset = np.loadtxt(p.NAME_FOR_GENERAL_OUTPUT_DIR+'/'+ 'ML_COL.dat')
               arr = np.reshape(arr, (dataset.shape[0],1))
               result = np.append(dataset, arr, 1)
               np.savetxt(p.NAME_FOR_GENERAL_OUTPUT_DIR+'/'+ 'ML_COL.dat', result, delimiter=" ", fmt="% 1.12e")
