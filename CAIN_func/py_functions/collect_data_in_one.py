#================================================================
# AUTHORS: I. Drebot
# Preparing data from CAIN to analyse
#================================================================

#read file from CAIN remove first line and replace "D" by "e"
def collect_data_in_one():


    import os
    import numpy as np
    import initial_param as p
    import shutil
    # define function to replace "D" by "e" in DAT file
    # from FORTRAN notation to PYTHON
    def replace_d_exp(s):
        return s.replace(b'D', b'e')

    data_f=[0,0,0,0,0,0,0,0,0,0,0,0,0,0]
    K0=[]
    #start loop for
    out_pwd=os.getcwd()
    for ni in range(1,p.stat_increase+1):
        #print(ni)
        if os.path.isfile(out_pwd + "/" + p.NAME_FOR_GENERAL_OUTPUT_DIR+'/'+ p.NAME_FOR_OUTPUT_DIR+ '/cain_tmp/cain_output_photons_' + str(ni) + '.dat') and os.path.getsize(out_pwd + "/" + p.NAME_FOR_GENERAL_OUTPUT_DIR+'/'+ p.NAME_FOR_OUTPUT_DIR+ '/cain_tmp/cain_output_photons_' + str(ni) + '.dat')>0:
            data=[]
            data = np.loadtxt(out_pwd + "/" + p.NAME_FOR_GENERAL_OUTPUT_DIR+'/'+ p.NAME_FOR_OUTPUT_DIR+ '/cain_tmp/cain_output_photons_' + str(ni) + '.dat', skiprows=1, converters={n: replace_d_exp for n in range(14)})
            data_f=np.vstack([data_f,data])
        else:
            print('++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++')
            print('                 !!!!  NO photonos from CAIN  !!!!                  ')
            print('++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++')

    data_f= np.delete(data_f, (0), axis=0) # remove first row with data_f=[0,0,0,0,0,0,0,0,0,0,0,0,0,0]



    xp_phot=data_f[:,8]
    yp_phot=data_f[:,9]
    zp_phot=data_f[:,10]


    phot_angle=np.sign(xp_phot)*np.arctan(np.sqrt(xp_phot**2+yp_phot**2)/zp_phot)

    theta=0.005
    col=np.where(abs(phot_angle) < theta)


    K0=np.squeeze(data_f[col,0])
    genname0=np.squeeze(data_f[col,1])
    weight0=np.squeeze(data_f[col,2])/p.stat_increase
    Z_deviation=np.squeeze(data_f[col,3])
    X_deviation=np.squeeze(data_f[col,4])
    Y_deviation=np.squeeze(data_f[col,5])
    Z_deviation=np.squeeze(data_f[col,6])
    energy_deviation=np.squeeze(data_f[col,7])
    Pxi=np.squeeze(data_f[col,8])
    Pyi=np.squeeze(data_f[col,9])
    Pzi=np.squeeze(data_f[col,10])
    Sx=np.squeeze(data_f[col,11])
    Sy=np.squeeze(data_f[col,12])
    Ss=np.squeeze(data_f[col,13])


    np.savetxt(p.NAME_FOR_GENERAL_OUTPUT_DIR+'/'+p.NAME_FOR_OUTPUT_DIR + '/photons_data.txt', list(zip(K0, genname0, weight0, Z_deviation, X_deviation, Y_deviation, 0*Z_deviation, energy_deviation, Pxi, Pyi, Pzi, Sx, Sy, Ss)), fmt=' %i    %i       %1.12e % 1.12e % 1.12e % 1.12e % 1.12e % 1.12e % 1.12e % 1.12e % 1.12e % 1.12e % 1.12e % 1.12e ');
    os.remove(out_pwd + "/" + p.NAME_FOR_GENERAL_OUTPUT_DIR+'/'+ p.NAME_FOR_OUTPUT_DIR+ '/cain_tmp/beam.txt')

    shutil.make_archive(out_pwd + "/" + p.NAME_FOR_GENERAL_OUTPUT_DIR+'/'+ p.NAME_FOR_OUTPUT_DIR+ "/e_beam", 'zip', out_pwd + "/" + p.NAME_FOR_GENERAL_OUTPUT_DIR+'/'+ p.NAME_FOR_OUTPUT_DIR+ "/","e_beam.txt")
    os.remove(out_pwd + "/" + p.NAME_FOR_GENERAL_OUTPUT_DIR+'/'+ p.NAME_FOR_OUTPUT_DIR+ '/e_beam.txt')

    for ni in range(1,p.stat_increase+1):
        #print(ni)
        if os.path.isfile(out_pwd + "/" + p.NAME_FOR_GENERAL_OUTPUT_DIR+'/'+ p.NAME_FOR_OUTPUT_DIR+ '/cain_tmp/cain_output_photons_' + str(ni) + '.dat') and os.path.getsize(out_pwd + "/" +p.NAME_FOR_GENERAL_OUTPUT_DIR+'/'+  p.NAME_FOR_OUTPUT_DIR+ '/cain_tmp/cain_output_photons_' + str(ni) + '.dat')>0:
            os.remove(out_pwd + "/" + p.NAME_FOR_GENERAL_OUTPUT_DIR+'/'+ p.NAME_FOR_OUTPUT_DIR+ '/cain_tmp/cain_output_photons_' + str(ni) + '.dat')
