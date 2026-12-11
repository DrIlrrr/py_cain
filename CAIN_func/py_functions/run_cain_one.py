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
import subprocess
import spectrum_plot
import write_initial_cain
#import call_cain
import create_list_of_dir
import create_el_beam
import save_data_into_H5
import save_electrons_data_into_H5
import save_initial_electrons_data_into_H5

out_pwd=os.getcwd()+'/'+p.NAME_FOR_GENERAL_OUTPUT_DIR
if os.path.isdir(out_pwd):
   shutil.rmtree(out_pwd)
os.mkdir(out_pwd)

open(out_pwd+"/ML_COL.dat", "w")
os.remove(out_pwd+"/ML_COL.dat") 
open(out_pwd+"/ML_COL.dat", "w")


create_list_of_dir.create_list_of_dir()


create_el_beam.create_el_beam()

# parameters_for_this_sim.parameters_for_this_sim()
write_initial_cain.write_initial_cain(1)


# #run CAIN using 5 paralel process
working_dir_pwd=os.getcwd();
cain_home_dir=working_dir_pwd + "/CAIN_func/"
cain_tmp=working_dir_pwd + '/' + p.NAME_FOR_GENERAL_OUTPUT_DIR +'/'+ p.NAME_FOR_OUTPUT_DIR + '/cain_tmp/'

print('++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++')
# print('cain_tmp = ' + cain_tmp)
# print('cain_home_dir = ' + cain_home_dir)
print('++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++')

myinput = open(cain_tmp+'initial_' + str(1) + '.i')
myoutput = open(cain_tmp+'cain_out_' + str(1) + '.txt', 'w')
result = subprocess.Popen([cain_home_dir + 'cain_compiled.gcc'], stdin=myinput, stdout=myoutput,cwd=cain_tmp)
result.wait()




save_data_into_H5.save_data_into_H5()
save_electrons_data_into_H5.save_electrons_data_into_H5()
save_initial_electrons_data_into_H5.save_initial_electrons_data_into_H5()

print('++++++++++++++++++++++++++++++DATA++++SAVED+++++++++++++++++++++++++++++')

spectrum_plot.spectrum_plot()
print('++++++++++++++++++++++++++++++PLOTS++++DONE+++++++++++++++++++++++++++')





# import collect_data_in_one
# collect_data_in_one.collect_data_in_one()

# import spectrum_plot
# spectrum_plot.spectrum_plot()

# import save_data_for_ML_in_aperture
# save_data_for_ML_in_aperture.save_data_for_ML_in_aperture()

os.popen('find . | grep -E "(__pycache__|\.pyc|\.pyo$)" | xargs rm -rf')
