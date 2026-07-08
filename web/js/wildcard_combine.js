import { app } from "../../scripts/app.js";

const NODE_TYPES = ["NDBX_StringCombine", "NDBX_WildcardCombine"];
const PREFIX = "option_";

app.registerExtension({
    name: "NDBX.WildcardCombine",
    async beforeRegisterNodeDef(nodeType, nodeData) {
        if (!NODE_TYPES.includes(nodeData.name)) return;

        const onNodeCreated = nodeType.prototype.onNodeCreated;
        nodeType.prototype.onNodeCreated = function () {
            onNodeCreated?.apply(this, arguments);
            this._ndbxSyncOptions();
        };

        const configure = nodeType.prototype.configure;
        nodeType.prototype.configure = function (info) {
            this._ndbxRestoring = true;
            try {
                configure?.apply(this, arguments);
            } finally {
                this._ndbxRestoring = false;
            }
            this._ndbxSyncOptions();
            this.setDirtyCanvas(true, true);
        };

        nodeType.prototype._ndbxSyncOptions = function () {
            let options = this.inputs.filter(inp => inp.name.startsWith(PREFIX));

            while (options.length > 1 && options[options.length - 1].link === null) {
                this.removeInput(this.inputs.indexOf(options.pop()));
            }

            if (options.length === 0 || options[options.length - 1].link !== null) {
                this.addInput(`${PREFIX}${options.length + 1}`, "STRING", { forceInput: true });
            }

            this.inputs
                .filter(inp => inp.name.startsWith(PREFIX))
                .forEach((inp, i) => (inp.name = `${PREFIX}${i + 1}`));
        };

        const onConnectionsChange = nodeType.prototype.onConnectionsChange;
        nodeType.prototype.onConnectionsChange = function (type, index, connected, link_info) {
            onConnectionsChange?.apply(this, arguments);

            if (type !== LiteGraph.INPUT) return;
            if (this._ndbxRestoring || this._ndbxUpdating) return;

            this._ndbxUpdating = true;
            try {
                this._ndbxSyncOptions();
                this.setDirtyCanvas(true, true);
            } finally {
                this._ndbxUpdating = false;
            }
        };
    },
});