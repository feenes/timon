The Timon Configfile
======================

Timon can be configured with one configfile. 
Lateron we might add features allowing to split the config into multiple files. 

We might also develop some better kind of inheritance in the future, but in the moment the main idea is to use 
little inheritance and simple code to handle the configuration.

Config Sections Overview
-------------------------

* Header sections (config type, version)
* probe description section (what to monitor)
* schedule description (when / how often to monitor)
* Host description section (whom to monitor)
* user section (whom to notify on state changes)
* notifier description (how to notify in state changes)
* default values for sections 
* resource section (not implented/TBD: configuration to limit resources)
* service section (not implemented/TBD: how to control timon while running)
* plugin section (not implemenrted/TBD: how to add plugins)


Host tags
---------

Add an optional ``tags`` list to a host. For example::

    hosts:
      web:
        addr: web.example.test
        tags: [production, http]
      database:
        addr: db.example.test
        tags: [production, database]

Tags must be non-empty strings, and are preserved when the YAML configuration
is compiled. An omitted, empty, or null list means the host has no tags.
The HTTP server's ``GET /api/backport/hosts/`` response includes a ``tags``
array for every host, so a frontend can filter hosts by tag. Tags do not change
probe scheduling or notification behavior.
