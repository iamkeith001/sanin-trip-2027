import Foundation
for arg in CommandLine.arguments.dropFirst(){
 let url=URL(fileURLWithPath:arg)
 do{
 let v=try url.resourceValues(forKeys:[.isUbiquitousItemKey,.ubiquitousItemIsUploadedKey,.ubiquitousItemIsUploadingKey,.ubiquitousItemUploadingErrorKey,.fileSizeKey])
 print(url.lastPathComponent,v.fileSize ?? 0,"iCloud",v.isUbiquitousItem as Any,"uploaded",v.ubiquitousItemIsUploaded as Any,"uploading",v.ubiquitousItemIsUploading as Any,"error",v.ubiquitousItemUploadingError as Any)
 }catch{ print(error) }
}
