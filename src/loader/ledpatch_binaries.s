.section ".rodata"
.align 4 # which either means 4 or 2**4 depending on arch!

.global _ledpatch_app_start
.type _ledpatch_app_start, @object
_ledpatch_app_start:
.incbin "ultimate.app"
.global _ledpatch_app_end
_ledpatch_app_end:
