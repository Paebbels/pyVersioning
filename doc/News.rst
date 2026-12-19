.. _NEWS:

News
####

See :gh:`pyVersioning Release Pages <Paebbels/pyVersioning/releases>` for detail release notes on every release.


Version 0.19.0 (2026)
*********************

.. topic:: :gh:`v0.19.0 - unreleased <Paebbels/pyVersioning/releases/v0.19.0>`

   .. rubric:: Breaking Changes

   * ⚠️ Derived exceptions end in ``Error``: ``ServiceException`` |rarr|
     :exc:`~pyVersioning.CIService.ServiceError`, ``ToolException`` |rarr| :exc:`~pyVersioning.ToolError`. The root
     :exc:`~pyVersioning.VersioningException` keeps its name. The old names are gone, not kept as aliases.

   .. rubric:: Changes

   * pyTooling 10.3 is required (``>= 10.3.0, < 11.0``); Python 3.11 to 3.15 are supported.

   .. rubric:: Bug Fixes

   * :class:`~pyVersioning.Compiler` without a version raised ``ValueError``; the version defaults to ``v0.0.0`` now, as
     for :class:`~pyVersioning.Project`.

   .. rubric:: Documentation

   * The documentation is built with pyTooling.Sphinx 1.2 instead of sphinx-reports: dependency tables, badges, and
     report pages per testsuite, source file and module. The prolog defines nothing the extension provides.
   * Doc-strings: ``:returns:`` fields, parameters of constructors and CLI handlers, read-only properties and class
     fields documented; Sphinx 9.2 (the ``doc`` extra needs Python 3.13+).
   * The dependency tables read the license overrides shared by every repository
     (:gh:`pyTooling/PackageOverrides <pyTooling/PackageOverrides>`); they state every package
     :file:`doc/Dependency.PackageOverrides.yaml` named, so the file is removed.

   .. rubric:: Unit Tests

   * Tests derive from pyTooling's ``Testcase`` and run in parallel with pytest-xdist.

   .. rubric:: CI Pipeline

   * Pipeline on pyTooling/Actions ``@r9``, tested with Python 3.11 to 3.15. A release is checked for a matching version
     and a version not yet on PyPI; only the wheel is published on PyPI.
