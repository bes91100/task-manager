import jenkins.model.Jenkins
import org.jenkinsci.plugins.workflow.job.WorkflowJob
import hudson.model.Cause

// Change this to the actual full name of the existing main branch job.
def jobName = 'task-manager/main'
def job = Jenkins.get().getItemByFullName(jobName, WorkflowJob.class)
if (job != null && job.isBuildable()) {
    job.scheduleBuild2(10, new Cause.UserIdCause())
    println("Task Manager startup build queued: ${jobName}")
} else {
    println("Task Manager startup build not queued: check job name ${jobName}")
}
