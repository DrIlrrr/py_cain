#================================================================
# AUTHORS: I. Drebot
# Preparing data from CAIN to analyse
#================================================================

#read file from CAIN remove first line and replace "D" by "e"
def save_initial_electrons_data_into_H5():


    import os
    import numpy as np
    import initial_param as p
    import shutil
    import h5py
    # define function to replace "D" by "e" in DAT file
    # from FORTRAN notation to PYTHON
    # def replace_d_exp(s):
    #     return s.replace(b'D', b'e')



    #create H5 database
    hf = h5py.File(p.NAME_FOR_GENERAL_OUTPUT_DIR+'/'+p.NAME_FOR_OUTPUT_DIR + '/data_el_initial.h5', 'w')


    out_pwd=os.getcwd()

    if os.path.isfile(out_pwd + "/" + p.NAME_FOR_GENERAL_OUTPUT_DIR+'/'+ p.NAME_FOR_OUTPUT_DIR+ '/e_beam.txt') and os.path.getsize(out_pwd + "/" + p.NAME_FOR_GENERAL_OUTPUT_DIR+'/'+ p.NAME_FOR_OUTPUT_DIR+ '/e_beam.txt')>0:
        data=[]
        data = np.loadtxt(out_pwd + "/" + p.NAME_FOR_GENERAL_OUTPUT_DIR+'/'+ p.NAME_FOR_OUTPUT_DIR+ '/e_beam.txt')#, skiprows=1, converters={n: replace_d_exp for n in range(14)})
        
    
        K0=data[:,0]
        genname0=data[:,1]
        weight0=data[:,2]
        T_deviation=data[:,3]
        X_deviation=data[:,4]
        Y_deviation=data[:,5]
        # Z_deviation=data[:,6]
        Z_deviation=data[:,3] # for CAIN Z_deviation is T_deviation just for initia check always
        energy_deviation=data[:,7]
        Pxi=data[:,8]
        Pyi=data[:,9]
        Pzi=data[:,10]
        Sx=data[:,11]
        Sy=data[:,12]
        Ss=data[:,13]

  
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

    os.remove(out_pwd + "/" + p.NAME_FOR_GENERAL_OUTPUT_DIR+'/'+ p.NAME_FOR_OUTPUT_DIR+ '/e_beam.txt')
