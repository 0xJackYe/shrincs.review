# Directory flush of a renamed counter file, Linux tag v6.12

Commit `adc218676eef25575469234709c2d87185ca223a` (tag v6.12). Line numbers are that tree. Nothing here was executed: the machine kernel 6.12.115+ has no vfat or exfat filesystem, and `mount -t vfat` returned "unknown filesystem type 'vfat'".

## Store sequence

Both stores do this before they return the spent counter.

1. Write the new counter into a temporary file and `fsync` that file.
2. `rename` the temporary file over the saved counter.
3. `fsync` the directory.

Wallet: `src/shrincs/state.rs` lines 293-307, comment at lines 226-228 and line 305. Rust driver: `driver/src/file_store.rs` lines 204-224, platform note at lines 56-57.

## FAT32, default mount (not dirsync)

Temporary-file `fsync` is `fat_file_fsync` (`fs/fat/file.c` lines 186-200). It writes the file's data and inode, then the allocation-table inode's buffers, then flushes the device. At this moment the temporary name's directory slot points at the new cluster.

`rename` of a file over an existing name is `vfat_rename` (`fs/fat/namei_vfat.c` lines 931-996). It detaches the old saved-counter inode, attaches the temporary file's inode to that directory position, and calls `vfat_sync_ipos` (lines 902-908). Without `dirsync`, that only marks the inode dirty. It does not write the slot. `fat_remove_entries` (`fs/fat/dir.c` lines 1041-1065) then marks the temporary name deleted and attaches that buffer to the directory.

The replaced inode is evicted with its directory position already cleared (`fat_evict_inode`, `fs/fat/inode.c` lines 651-664), so its clusters can be freed in the allocation table and its slot is not rewritten. The slot's new start cluster and size are written only by `__fat_write_inode` (lines 851-909), which has not run.

Directory `fsync` uses `fat_dir_operations` (`fs/fat/dir.c` lines 870-878), which is `fat_file_fsync` again. `__generic_file_fsync` (`fs/libfs.c` lines 1521-1549) writes buffers attached to the directory inode and then the directory inode. `fat_file_fsync` also writes the allocation-table inode's buffers and flushes the device. The counter file's inode is a different inode, still dirty, and is not written.

A later read of cluster offset 0 is `fat_get_cluster` (`fs/fat/cache.c` lines 225-245). It sets the on-disk cluster to the start cluster in the directory slot and, when the offset is 0, returns without reading the allocation table. The slot still names the previous cluster. Those bytes are the previous counter. The new bytes are in clusters the saved name does not point at.

## exFAT

`exfat_rename_file` (`fs/exfat/namei.c` lines 985-1049) rewrites the temporary file's directory entries to the saved name when the new name fits in the same number of entries. A 96-character hex name plus `.tmp` is 100 characters and plus `.state` is 102; both need seven 15-character name entries, so the name is rewritten in place and the stream entry, which holds the cluster, is kept. `__exfat_rename` (lines 1197-1210) then deletes the old saved name's entries. `exfat_put_dentry_set` (`fs/exfat/dir.c` lines 561-577) calls `exfat_update_bhs` (`fs/exfat/misc.c` lines 173-189), which marks those buffers dirty and waits only if the directory is `dirsync`.

Directory `fsync` is `exfat_file_fsync` (`fs/exfat/file.c` lines 516-532; directory operations at `fs/exfat/dir.c` lines 310-318). After the generic file flush it calls `sync_blockdev` on the volume and then flushes the device. `sync_blockdev` writes the dirty directory-entry buffers. After it returns, the saved name's stream entry points at the new cluster.

A power cut while `sync_blockdev` is still running can persist only some of those buffers. That call has not returned, so the store has not returned the counter and no signature has been made.
