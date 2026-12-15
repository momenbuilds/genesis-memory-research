"""Retry only unfinished subjects with the same frozen arms and cache."""
import json
from phase6.common import D,run
from phase6.frozen import systems
from collections import defaultdict
arms={'h5','h10','h20','v4','unary','adaptive','aggregate','turn20','hier20'}
done=defaultdict(set)
def missing(d):
    if done[d['question_id']]!=arms:
        yield from systems(d)
if __name__=='__main__':
    for row in map(json.loads,(D/'test.jsonl').open()):
        done[row['id']].add(row['arm'])
    run('test',missing,2)
