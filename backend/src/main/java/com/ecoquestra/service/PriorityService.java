package com.ecoquestra.service;
import com.ecoquestra.entity.PollutionReport; import org.springframework.stereotype.Service; import java.time.Duration; import java.time.Instant;
@Service public class PriorityService {
 public void assess(PollutionReport r,long nearbyIndependent,long recurrence){int severity=switch(r.severity){case "CRITICAL"->100;case "LOW"->25;default->60;};double age=Math.min(100,Duration.between(r.createdAt,Instant.now()).toHours()/24.0*12.5);int nearby=(int)Math.min(100,nearbyIndependent*20);int recur=(int)Math.min(100,recurrence*25);r.priorityScore=(int)Math.round(severity*.40+nearby*.25+age*.20+recur*.15);r.priorityLevel=r.priorityScore>=75?"CRITICAL":r.priorityScore>=45?"MODERATE":"LOW";}
}