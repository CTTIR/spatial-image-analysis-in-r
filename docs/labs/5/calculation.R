xy <- rbind(c(0,0),c(1,0),c(0,1),c(1,1),c(5,5))
d <- as.matrix(dist(xy))
diag(d) <- Inf
degree <- function(r) {
  g <- rowSums(d <= r)
  c(Edges=sum(g)/2, All=mean(g), Square=mean(g[1:4]))
}
r <- c(.9,1,1.1,1.4,1.5)
out <- data.frame(Radius=r,t(vapply(r,degree,numeric(3))))
stopifnot(out$All[3]==1.6,out$Square[5]==3)
print(out)
write.csv(out,"B5.csv",row.names=FALSE)
