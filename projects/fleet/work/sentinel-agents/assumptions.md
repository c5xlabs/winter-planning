# Sentinel agents assumptions

## Only events it can see wake it (assume:wakes-within-reach)

An operator who lets a sentinel reach only `winter` does not expect `blizzard`'s events to wake it, so we assume an
event wakes a sentinel only when its identity can see the project the event is in, and that an interval wakes a project
sentinel once for each such project. `product:wake-react-stop` lists the events and does not say from which projects.
