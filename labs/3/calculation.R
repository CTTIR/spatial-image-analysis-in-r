tile <- rep(1:2,each=3)
local.x <- c(42,98,105,8,15,73)
global.x <- local.x + c(0,90)[tile]
keep <- ifelse(tile==1,global.x<100,global.x>=100)
out <- data.frame(Tile=tile,Local=local.x,Global=global.x,Keep=as.integer(keep))
stopifnot(sum(keep)==4,!anyDuplicated(global.x[keep]))
print(out)
write.csv(out,"B3.csv",row.names=FALSE)
