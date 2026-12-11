#================================================================
# AUTHORS: I. Drebot
# Create directores for output
#================================================================

def create_list_of_dir():

   import os
   import shutil
   import initial_param as p

   out_pwd=os.getcwd()+'/'+p.NAME_FOR_GENERAL_OUTPUT_DIR
   # if os.path.isdir(out_pwd):
   #    shutil.rmtree(out_pwd)
   # os.mkdir(out_pwd)

   # print(out_pwd)

   if os.path.isdir(out_pwd + "/" + p.NAME_FOR_OUTPUT_DIR):
      shutil.rmtree(out_pwd + "/" + p.NAME_FOR_OUTPUT_DIR)
      #os.rmdir(out_pwd + "/" + NAME_FOR_OUTPUT_DIR)

   os.mkdir(out_pwd + "/" + p.NAME_FOR_OUTPUT_DIR)
   shutil.copyfile(os.getcwd() + '/initial_param.py', out_pwd + "/" + p.NAME_FOR_OUTPUT_DIR+ '/initial_param.py')
   shutil.copyfile(os.getcwd() + '/run_cain_shell.py', out_pwd + "/" + p.NAME_FOR_OUTPUT_DIR+ '/run_cain_shell.py')

   # open(out_pwd+"/ML.dat", "w")
   # os.remove(out_pwd+"/ML.dat") 
   # open(out_pwd+"/ML.dat", "w")
   # os.mkdir('out')

   CAIN_tmp_dir=out_pwd + "/" + p.NAME_FOR_OUTPUT_DIR + "/cain_tmp";
   # Main working directory for CAIN
   os.mkdir(CAIN_tmp_dir)
