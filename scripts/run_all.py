from analysis import run
from plot_all import run as plot
from storm_targets import run as score
import runpy
from pathlib import Path

if __name__ == '__main__':
    runpy.run_path(str(Path(__file__).with_name("01_prepare_catalog.py")),run_name="__main__")
    run()
    score()
    runpy.run_path(str(Path(__file__).with_name("verify_leads.py")))
    runpy.run_path(str(Path(__file__).with_name("diagnostics.py")))
    runpy.run_path(str(Path(__file__).with_name("trends.py")))
    runpy.run_path(str(Path(__file__).with_name("plot_leads.py")))
    runpy.run_path(str(Path(__file__).with_name('paper_figures.py')))
    plot()
