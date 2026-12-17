use strict;
use MdmDiscoveryScript;
open my $f,'<','results/coords.txt' or die;
my (@p,@symbols);
while(<$f>){my ($s,@xyz)=split;push @p,Mdm::Point::Create(@xyz);push @symbols,$s;}
my %r=(O=>1.52,C=>1.70,H=>1.20);
open my $out,'>','results/ds.csv' or die;
print $out "oxygen,carbonyl_O_distance,probe_radius,free,total\n";
for my $k (9,2){
 my $o=$p[$k];
 for my $probe (1.2,1.4,1.6){
 my $n=500;my $free=0;
 for(my $i=0;$i<$n;$i++){
 my $z=1-2*($i+0.5)/$n;my $t=$i*2.399963229728653;
 my $d=1.52+$probe;my $h=$d*sqrt(1-$z*$z);
 my $q=Mdm::Point::Create($o->X+$h*cos($t),$o->Y+$h*sin($t),$o->Z+$z*$d);
 my $ok=1;
 for my $j (0..$#p){next if $j==$k;if($q->CalculateDistance($p[$j])<$r{$symbols[$j]}+$probe){$ok=0;last;}}
 $free+=$ok;
 }
 print $out join(',',1+$k,$o->CalculateDistance($p[0]),$probe,$free,$n),"\n";
 }}
