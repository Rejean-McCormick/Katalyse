import argparse,logging,time
from .service import Service
from .jobs import JobStore

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--once',action='store_true');args=ap.parse_args();logging.basicConfig(level=logging.INFO)
    jobs=JobStore(Service())
    if args.once:jobs.work_once();return
    while True:
        if not jobs.work_once():time.sleep(.75)
if __name__=='__main__':main()
