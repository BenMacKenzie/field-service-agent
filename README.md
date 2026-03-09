### Step 1

1. Create a volume for traces (This may be only a problem for fevm workspaces)
2. Create an experiment somewhere in your workspace (not git repo..this is a pain).  It's nice to do this explicitly anyway so you can actually see it.  Specify the volume above in as the location.  Use dbfs prefix.
3. use this experiment in all notebooks 03 and 04.
4. run 01 and 02 to generate data.
5. run 03_agents.
6. deploy agent as app.  select the experiment created in step 2.
7. enable delta sync on traces.  this is the table to refernece for dashboard.


Observations

1. I have not been able to access model except through app.  Trying from notebook produces auth errors. Trying from cli produces empty result.
2. I tried this with an endpoint but not seeing traces.  Could be related to femv workspace? (i did try to enable the beta)
3. not sure if you really do need to use a volume for artifacts or not.  It did get me passed a dbfs error..but who knows.

