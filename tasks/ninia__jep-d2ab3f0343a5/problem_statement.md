improved import, improved exception handling

made hook.py work correctly when not using the default ClassEnquirer
fixed mistake in pyjclass.c
backed out fix for #11 since it broke backwards compatibility
map some common java exceptions to specific PyExc types to enable
 more precise catching of exceptions in python
updated tests of imports and exceptions

Change-Id: I58638192ca7b17e8faf61e1dda9d589ff7f05b8d
