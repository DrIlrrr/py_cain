#================================================================
# AUTHORS: I. Drebot
# Shell for cain
#================================================================
#import os
#os.chdir('CAIN_func')


import initial_param as p
import sys
import os
out_pwd=os.getcwd()
sys.path.append(out_pwd + '/CAIN_func/py_functions')


import write_initial_cain
import call_cain
import create_list_of_dir
import create_el_beam
import shutil


out_pwd=os.getcwd()+'/'+p.NAME_FOR_GENERAL_OUTPUT_DIR
if os.path.isdir(out_pwd):
   shutil.rmtree(out_pwd)
os.mkdir(out_pwd)

open(out_pwd+"/ML_COL.dat", "w")
os.remove(out_pwd+"/ML_COL.dat") 
open(out_pwd+"/ML_COL.dat", "w")

for pni in range(1,20,1):
    
    p.norm_emit_x=(pni/20)*1e-6
    p.norm_emit_y=(pni/20)*1e-6   
    print(p.norm_emit_x)

    for pnii in range(50,100,3):
        p.sigma_e_x=pnii*1e-6;
        p.sigma_e_y=pnii*1e-6;
        print(pni)
        print(pnii)

        for pniii in range(1,10,2):
            p.shifting_electrons_x=pnii*1e-6


            p.NAME_FOR_OUTPUT_DIR='out_'+str(pni)+'_'+str(pnii)+'_'+str(pniii);

            create_list_of_dir.create_list_of_dir()
            create_el_beam.create_el_beam()
            import parameters_for_this_sim
            parameters_for_this_sim.parameters_for_this_sim()

            for ni in range(1,p.stat_increase+1):

                write_initial_cain.write_initial_cain(ni)

                call_cain.call_cain()
                

            import collect_data_in_one
            collect_data_in_one.collect_data_in_one()
            
            import spectrum_plot
            spectrum_plot.spectrum_plot()

            import save_data_for_ML_in_aperture
            save_data_for_ML_in_aperture.save_data_for_ML_in_aperture()

os.popen('find . | grep -E "(__pycache__|\.pyc|\.pyo$)" | xargs rm -rf')
