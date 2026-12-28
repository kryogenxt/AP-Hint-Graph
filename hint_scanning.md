# Hint Scanning Information

## Game Support
- Accurate hint scanning requires proper Universal Tracker Support.
- [A few games do state explicit support for UT.](https://archipelago.miraheze.org/wiki/Category:Implementations_with_dedicated_Universal_Tracker_support)
- Most games *should* generally work out of the box, but a few games may need extra support or YAML configuration.
- If a game doesn't work properly, check the UT Github or preferably the [UT discord channel](https://discord.com/channels/731205301247803413/1367270230635839539) for support. (Do not bother world devs for support with 3rd party trackers.)

## Scan Behavior
- Scans always search **your sent item** hints to match **your received location** hints.
- This means players can only scan their own hints and not someone else's.
- Go Mode is also a searchable location.
- **Items and locations not hinted for cannot be scanned or searched.** If you can't reach a location without an item, you must hint for that item for the graph to show the connection.
- Locations cannot be graphed unless all potential items needed to unlock it have been obtained or hinted.
  - Hint scans also support UT's `/manually_collect` and `/reset_manually_collect` command.
  - This can be used to manually add or reset an item for tracking or graphing purposes.
- Hints marked as Avoid or Found or always ignored.
- Other settings (non-progression items, non-Priority status, etc) can be individually set per scan.

## Scan Settings
### Depth Search (Default: 2)
This is how many hints to search together at a time. Some items may need to be searched together to unlock locations. (ie, a Pokemon HM & its respective badge.)

Specifying negative values will search all available hints together.

### Max Search (Default: 1000)
This is the maximum number of hint combinations to search at a time. Cannot be negative.

This is essential to keep high depth searches at a reasonable limit. **Raise with caution.**
- Searching 5 hints at depth 2: [15 combinations](https://www.wolframalpha.com/input?i2d=true&i=Sum%5B5+choose+k%2C%7Bk%2C1%2C2%7D%5D)
- Searching 10 hints at depth 3: [175 combinations](https://www.wolframalpha.com/input?i2d=true&i=Sum%5B10+choose+k%2C%7Bk%2C1%2C3%7D%5D)
- Searching 20 hints at depth 5: [21699 combinations](https://www.wolframalpha.com/input?i2d=true&i=Sum%5B20+choose+k%2C%7Bk%2C1%2C5%7D%5D)

### Progression Only (Default: True)
This sets scans to only search for progression items. Progression items unlock new checks, and are therefore always able to be scanned.

If disabled, non-progression items can be scanned only if they're set to Priority status. This can be useful for graphing useful upgrades.

### Priority Only (Default: False)
This sets scans to only search for hints marked as Priority. This includes progression items.

If enabled, a progression item marked as No Priority or Unspecified will be ignored.

## Custom Hints
This is a beta feature I'm working on. It allows grouping multiple hints together for cleaner graphing.
This is useful if item logic works in pairs or generally unlock locations together.
The idea is to help visual graph cleanup.

For now I have a hard-coded list of games with limited support. Future versions will remove this and add a proper custom config file.
- Current game list:
  - **Pokemon**: HMs & Badges (gen 1-4)
  - **Hollow Knight**: Cloak, Crystal Heart, and Grubs.
  - **Zelda**: Skulltula & Maiamai
  - **Mario 64**: Power Stars
