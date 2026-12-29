# Long Thread · when a worker disappears

Run `python3 -B verify_recovery.py -v` here. Seven cases use fresh temporary SQLite databases and separate Python processes with synthetic data. No service or account is needed.

| Operation | Abrupt exit inside transaction | Exit after commit, before acknowledgement |
| --- | --- | --- |
| Send | Between human and reply writes, neither may remain | One pair and one active job |
| Deliver due work | After inserting the first update, no partial batch may remain | One ordered batch and a closed job |
| Stop | After recording stop, the job must still be active on rollback | One stop event and a closed job |

Each case then releases two retry processes together. Both must return successfully and leave exactly the expected rows. A seventh case races stop against completion after the first update. Either writer may win. If stop commits first, no subsequent update is allowed. A single run need not exercise both orders.

## Negative controls

In disposable copies of bridge.py, insert db.commit() immediately after the human event write and immediately before the stop event write. The two corresponding before-commit tests failed as intended. One found an orphan human message. The other found a closed job without a stop record.

## Applying this to the Mac app

Use a synthetic thread and a counting fake runner. Kill a worker after the fake runner accepts a pass but before local completion is recorded. On restart, compare the runner's accepted pass IDs with saved replies. Reconcile an uncertain result by stable activity and pass ID before repeating any external effect. Separately confirm that cancellation survives restart and suppresses subsequent passes.

The tests here cover the offline bridge's SQLite rows only. They cannot establish power-loss durability, exactly-once external work, or the behavior of the live continuation loop.
