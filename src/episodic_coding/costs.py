"""Logical work ledger; resource counts are not inference cost or task success."""

from . import CodingError
from .corpus import require

STAGES = {'formation','memory_write','memory_read','repository_search','reconstruction',
          'work','retry','evaluation','clarification'}


class Ledger:
    def __init__(self):
        self.events = []

    def add(self, stage, operation, *, units=1, byte_count=0, outcome='ok', retry_of=None):
        require(stage in STAGES and operation in {'copy','read','write','git','fixture','oracle','request'}, 'invalid cost operation')
        require(type(units) is int and 0 <= units <= 256)
        require(type(byte_count) is int and 0 <= byte_count <= 4*1024*1024)
        require(outcome in ('ok','failed','unavailable','invalid','timeout'))
        require(retry_of is None or type(retry_of) is int and 1 <= retry_of <= len(self.events))
        require(stage != 'retry' or retry_of is not None)
        require(len(self.events) < 256 and sum(e['bytes'] for e in self.events)+byte_count <= 4*1024*1024, 'cost budget exhausted')
        event = dict(sequence=len(self.events)+1, stage=stage, operation=operation,
                     units=units, bytes=byte_count, outcome=outcome, retry_of=retry_of)
        self.events.append(event)
        return event['sequence']

    def export(self):
        return {'events':[dict(e) for e in self.events], 'logical_bytes':sum(e['bytes'] for e in self.events),
                'operations':sum(e['units'] for e in self.events), 'inference':'NOT_MEASURED',
                'human_formation':'NOT_MEASURED','physical_io':'NOT_MEASURED'}


def validate_ledger(value):
    ledger = Ledger()
    try:
        for e in value['events']:
            require(set(e) == {'sequence','stage','operation','units','bytes','outcome','retry_of'})
            seq = ledger.add(e['stage'],e['operation'],units=e['units'],byte_count=e['bytes'],outcome=e['outcome'],retry_of=e['retry_of'])
            require(seq == e['sequence'])
        require(value == ledger.export(), 'cost totals mismatch')
    except (KeyError,TypeError,ValueError):
        raise CodingError('invalid cost ledger') from None
    return value
