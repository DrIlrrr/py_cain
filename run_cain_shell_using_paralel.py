#================================================================
# AUTHORS: I. Drebot
# Shell for cain
#================================================================
#import os
#os.chdir('CAIN_func')


import initial_param as p
import sys
import os
import shutil
from multiprocessing import Process
out_pwd=os.getcwd()
sys.path.append(out_pwd + '/CAIN_func/py_functions')


#import write_initial_cain
#import call_cain
# import create_list_of_dir
# import create_el_beam
import main_block #as main_block


out_pwd=os.getcwd()+'/'+p.NAME_FOR_GENERAL_OUTPUT_DIR
if os.path.isdir(out_pwd):
   shutil.rmtree(out_pwd)
os.mkdir(out_pwd)

open(out_pwd+"/ML_COL.dat", "w")
os.remove(out_pwd+"/ML_COL.dat") 
open(out_pwd+"/ML_COL.dat", "w")

# for ni_1 in range(1,11,1):
    
#     p.pulseE=ni_1
  
#     main_block.main_block(ni_1)#, ni_2, ni_3, ni_4, ni_5, ni_6)
    # p.stat_increase=10

# for ni_1 in range(1,3,1):
    
#     p.norm_emit_x=(ni_1*20)*1e-6
#     p.norm_emit_y=(ni_1*20)*1e-6   
    
    # for ni_2 in range(50,100,20):
    #     p.sigma_e_x=ni_2*1e-6;
    #     p.sigma_e_y=ni_2*1e-6;
      

    #     for ni_3 in range(1,10,3):
    #         p.shifting_electrons_x=ni_3*1e-6
    #         ni_4=0
    #         ni_5=0 
    #         ni_6=0

    # p.stat_increase=10

main_block.main_block()#, ni_2, ni_3, ni_4, ni_5, ni_6)
            
            
print('+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++')



# os.popen('find . | grep -E "(__pycache__|\.pyc|\.pyo$)" | xargs rm -rf')
os.popen(r'find . | grep -E "(__pycache__|\.pyc|\.pyo$)" | xargs rm -rf')
print('++++++++++++++++++++++++++++++++end+++++++++++++++++++++++++++++++++')