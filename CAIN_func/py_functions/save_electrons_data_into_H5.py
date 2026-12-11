#================================================================
# AUTHORS: I. Drebot
# Preparing data from CAIN to analyse
#================================================================
#v.2 fixed bug with saving electrons data into H5 file
#read file from CAIN remove first line and replace "D" by "e"
def save_electrons_data_into_H5():


    import os
    import numpy as np
    import initial_param as p
    import shutil
    import h5py
    # define function to replace "D" by "e" in DAT file
    # from FORTRAN notation to PYTHON
    # def replace_d_exp(s):
    #     return s.replace(b'D', b'e')
    def replace_d_exp(s):
    # FORTRAN: 1.23D+05 -> Python: 1.23e+05
        if isinstance(s, bytes):
            s = s.decode()
        return float(s.replace('D', 'e').replace('d', 'e'))

    data_f=[0,0,0,0,0,0,0,0,0,0,0,0,0,0]
    # K0=[]
    #start loop for

    #create H5 database
    hf = h5py.File(p.NAME_FOR_GENERAL_OUTPUT_DIR+'/'+p.NAME_FOR_OUTPUT_DIR + '/data_el.h5', 'w')


    out_pwd=os.getcwd()
    for ni in range(1,p.stat_increase+1):
        #print(ni)
        if os.path.isfile(out_pwd + "/" + p.NAME_FOR_GENERAL_OUTPUT_DIR+'/'+ p.NAME_FOR_OUTPUT_DIR+ '/cain_tmp/cain_output_electrons_' + str(ni) + '.dat') and os.path.getsize(out_pwd + "/" + p.NAME_FOR_GENERAL_OUTPUT_DIR+'/'+ p.NAME_FOR_OUTPUT_DIR+ '/cain_tmp/cain_output_electrons_' + str(ni) + '.dat')>0:
            data=[]
            data = np.loadtxt(out_pwd + "/" + p.NAME_FOR_GENERAL_OUTPUT_DIR+'/'+ p.NAME_FOR_OUTPUT_DIR+ '/cain_tmp/cain_output_electrons_' + str(ni) + '.dat', skiprows=1, converters={n: replace_d_exp for n in range(14)})
           
            K0=data[:,0]
            genname0=data[:,1]
            weight0=data[:,2]/p.stat_increase
            T_deviation=data[:,3]
            X_deviation=data[:,4]
            Y_deviation=data[:,5]
            Z_deviation=data[:,6]
            energy_deviation=data[:,7]
            Pxi=data[:,8]
            Pyi=data[:,9]
            Pzi=data[:,10]
            Sx=data[:,11]
            Sy=data[:,12]
            Ss=data[:,13]

            

            if ni==1:
                hf.create_dataset('K0', data=K0, compression="gzip", chunks=True, maxshape=(None,)) 
                hf.create_dataset('genname0', data=genname0, compression="gzip", chunks=True, maxshape=(None,)) 
                hf.create_dataset('weight0', data=weight0, compression="gzip", chunks=True, maxshape=(None,)) 
                hf.create_dataset('T_deviation', data=T_deviation, compression="gzip", chunks=True, maxshape=(None,)) 
                hf.create_dataset('X_deviation', data=X_deviation, compression="gzip", chunks=True, maxshape=(None,)) 
                hf.create_dataset('Y_deviation', data=Y_deviation, compression="gzip", chunks=True, maxshape=(None,)) 
                hf.create_dataset('Z_deviation', data=Z_deviation, compression="gzip", chunks=True, maxshape=(None,)) 
                hf.create_dataset('energy_deviation', data=energy_deviation, compression="gzip", chunks=True, maxshape=(None,)) 
                hf.create_dataset('Pxi', data=Pxi, compression="gzip", chunks=True, maxshape=(None,)) 
                hf.create_dataset('Pyi', data=Pyi, compression="gzip", chunks=True, maxshape=(None,)) 
                hf.create_dataset('Pzi', data=Pzi, compression="gzip", chunks=True, maxshape=(None,)) 
                hf.create_dataset('Sx', data=Sx, compression="gzip", chunks=True, maxshape=(None,)) 
                hf.create_dataset('Sy', data=Sy, compression="gzip", chunks=True, maxshape=(None,)) 
                hf.create_dataset('Ss', data=Ss, compression="gzip", chunks=True, maxshape=(None,)) 
            else:
                # with h5py.File('.\PreprocessedData.h5', 'a') as hf:
                hf["K0"].resize((hf["K0"].shape[0] + K0.shape[0]), axis = 0)
                hf["K0"][-K0.shape[0]:] = K0
                hf["genname0"].resize((hf["genname0"].shape[0] + genname0.shape[0]), axis = 0)
                hf["genname0"][-genname0.shape[0]:] = genname0
                hf["weight0"].resize((hf["weight0"].shape[0] + weight0.shape[0]), axis = 0)
                hf["weight0"][-weight0.shape[0]:] = weight0
                hf["T_deviation"].resize((hf["T_deviation"].shape[0] + T_deviation.shape[0]), axis = 0)
                hf["T_deviation"][-T_deviation.shape[0]:] = T_deviation
                hf["X_deviation"].resize((hf["X_deviation"].shape[0] + X_deviation.shape[0]), axis = 0)
                hf["X_deviation"][-X_deviation.shape[0]:] = X_deviation
                hf["Y_deviation"].resize((hf["Y_deviation"].shape[0] + Y_deviation.shape[0]), axis = 0)
                hf["Y_deviation"][-Y_deviation.shape[0]:] = Y_deviation
                hf["Z_deviation"].resize((hf["Z_deviation"].shape[0] + Z_deviation.shape[0]), axis = 0)
                hf["Z_deviation"][-Z_deviation.shape[0]:] = Z_deviation
                hf["energy_deviation"].resize((hf["energy_deviation"].shape[0] + energy_deviation.shape[0]), axis = 0)
                hf["energy_deviation"][-energy_deviation.shape[0]:] = energy_deviation
                hf["Pxi"].resize((hf["Pxi"].shape[0] + Pxi.shape[0]), axis = 0)
                hf["Pxi"][-Pxi.shape[0]:] = Pxi
                hf["Pyi"].resize((hf["Pyi"].shape[0] + Pyi.shape[0]), axis = 0)
                hf["Pyi"][-Pyi.shape[0]:] = Pyi
                hf["Pzi"].resize((hf["Pzi"].shape[0] + Pzi.shape[0]), axis = 0)
                hf["Pzi"][-Pzi.shape[0]:] = Pzi
                hf["Sx"].resize((hf["Sx"].shape[0] + Sx.shape[0]), axis = 0)
                hf["Sx"][-Sx.shape[0]:] = Sx
                hf["Sy"].resize((hf["Sy"].shape[0] + Sy.shape[0]), axis = 0)
                hf["Sy"][-Sy.shape[0]:] = Sy
                hf["Ss"].resize((hf["Ss"].shape[0] + Ss.shape[0]), axis = 0)
                hf["Ss"][-Ss.shape[0]:] = Ss
                

        else:
            print('++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++')
            print('                 !!!!  NO electrons from CAIN  !!!!                  ')
            print('++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++')

    data_f= np.delete(data_f, (0), axis=0) # remove first row with data_f=[0,0,0,0,0,0,0,0,0,0,0,0,0,0]



    for ni in range(1,p.stat_increase+1):
         #print(ni)
        if os.path.isfile(out_pwd + "/" + p.NAME_FOR_GENERAL_OUTPUT_DIR+'/'+ p.NAME_FOR_OUTPUT_DIR+ '/cain_tmp/cain_output_electrons_' + str(ni) + '.dat') and os.path.getsize(out_pwd + "/" +p.NAME_FOR_GENERAL_OUTPUT_DIR+'/'+  p.NAME_FOR_OUTPUT_DIR+ '/cain_tmp/cain_output_electrons_' + str(ni) + '.dat')>0:
           os.remove(out_pwd + "/" + p.NAME_FOR_GENERAL_OUTPUT_DIR+'/'+ p.NAME_FOR_OUTPUT_DIR+ '/cain_tmp/cain_output_electrons_' + str(ni) + '.dat')
